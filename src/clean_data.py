import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# --- Загрузка ---
df = pd.read_csv(RAW_DIR / "IT_vacancies_full.csv")
print(f"Загружено: {len(df)} строк")

# --- Переименуем колонки в удобный вид ---
df = df.rename(columns={
    "Ids": "id",
    "Employer": "employer",
    "Name": "name",
    "Salary": "has_salary",
    "From": "salary_from",
    "To": "salary_to",
    "Experience": "experience",
    "Schedule": "schedule",
    "Keys": "skills",
    "Area": "city",
    "Professional roles": "role",
    "Published at": "published_at",
})

# --- Средняя зарплата ---
# Если есть обе границы — берём среднее
# Если только одна — берём её
df["salary_avg"] = df[["salary_from", "salary_to"]].mean(axis=1)

# --- Убираем выбросы по зарплате ---
# Зарплаты меньше 10к и больше 1млн — скорее всего ошибки
df = df[
    (df["salary_avg"].isna()) |
    ((df["salary_avg"] >= 10_000) & (df["salary_avg"] <= 1_000_000))
]

# --- Дата ---
df["published_at"] = pd.to_datetime(df["published_at"], utc=True)
df["month"] = df["published_at"].dt.month
df["day_of_week"] = df["published_at"].dt.day_name()

# --- Категория вакансии по названию ---
def categorize(name):
    name = str(name).lower()
    if any(w in name for w in ["аналитик", "analyst", "аналит"]):
        return "Аналитик"
    elif any(w in name for w in ["разработчик", "developer", "engineer", "инженер"]):
        return "Разработчик"
    elif any(w in name for w in ["менеджер", "manager", "project"]):
        return "Менеджер"
    elif any(w in name for w in ["дизайнер", "designer", "ux", "ui"]):
        return "Дизайнер"
    elif any(w in name for w in ["тестировщик", "qa", "tester", "quality"]):
        return "QA / Тестировщик"
    elif any(w in name for w in ["data scientist", "ml", "machine learning"]):
        return "Data Scientist"
    elif any(w in name for w in ["devops", "sre", "администратор", "admin"]):
        return "DevOps / Admin"
    else:
        return "Другое"

df["category"] = df["name"].apply(categorize)

# --- Статистика по очистке ---
print(f"\nПосле очистки: {len(df)} строк")
print(f"\nВакансий с зарплатой: {df['salary_avg'].notna().sum()}")
print(f"Вакансий без зарплаты: {df['salary_avg'].isna().sum()}")
print(f"\nРаспределение по категориям:")
print(df["category"].value_counts())
print(f"\nТоп-10 городов:")
print(df["city"].value_counts().head(10))

# --- Сохраняем ---
output = PROCESSED_DIR / "vacancies_clean.csv"
import re

def clean_skills(raw):
    if pd.isna(raw):
        return None
    # Убираем скобки, кавычки одинарные и двойные
    cleaned = re.sub(r"[\[\]'\"]", "", str(raw))
    # Разбиваем по запятой, чистим пробелы, убираем пустые
    skills = [s.strip() for s in cleaned.split(",") if s.strip()]
    return ", ".join(skills)

df["skills"] = df["skills"].apply(clean_skills)
df.to_csv(output, index=False, encoding="utf-8-sig")
print(f"\nГотово! Сохранено в: {output}")