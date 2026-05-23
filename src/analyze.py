import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
df = pd.read_csv(BASE_DIR / "data" / "processed" / "vacancies_clean.csv")

# Только вакансии с зарплатой
df_sal = df[df["salary_avg"].notna()].copy()

print("=" * 50)
print("1. МЕДИАННЫЕ ЗАРПЛАТЫ ПО КАТЕГОРИЯМ")
print("=" * 50)
salary_by_cat = (
    df_sal.groupby("category")["salary_avg"]
    .agg(["median", "mean", "count"])
    .rename(columns={"median": "медиана", "mean": "среднее", "count": "вакансий"})
    .sort_values("медиана", ascending=False)
    .astype({"медиана": int, "среднее": int})
)
print(salary_by_cat.to_string())

print("\n" + "=" * 50)
print("2. ЗАРПЛАТА АНАЛИТИКОВ ПО ОПЫТУ")
print("=" * 50)
analysts = df_sal[df_sal["category"] == "Аналитик"]
exp_salary = (
    analysts.groupby("experience")["salary_avg"]
    .agg(["median", "count"])
    .rename(columns={"median": "медиана", "count": "вакансий"})
    .astype({"медиана": int})
    .sort_values("медиана")
)
print(exp_salary.to_string())

print("\n" + "=" * 50)
print("3. ТОП-20 НАВЫКОВ У АНАЛИТИКОВ")
print("=" * 50)
analyst_skills = df[df["category"] == "Аналитик"]["skills"].dropna()

# Разбиваем строку навыков на отдельные слова
all_skills = []
for skills_str in analyst_skills:
    skills = [s.strip() for s in str(skills_str).split(",")]
    all_skills.extend(skills)

skills_series = pd.Series(all_skills)
top_skills = skills_series.value_counts().head(20)
print(top_skills.to_string())

print("\n" + "=" * 50)
print("4. МОСКВА VS САНКТ-ПЕТЕРБУРГ (аналитики)")
print("=" * 50)
cities = ["Москва", "Санкт-Петербург"]
city_sal = (
    analysts[analysts["city"].isin(cities)]
    .groupby("city")["salary_avg"]
    .agg(["median", "count"])
    .rename(columns={"median": "медиана", "count": "вакансий"})
    .astype({"медиана": int})
)
print(city_sal.to_string())

msk = city_sal.loc["Москва", "медиана"]
spb = city_sal.loc["Санкт-Петербург", "медиана"]
diff = round((msk - spb) / spb * 100)
print(f"\nМосква платит на {diff}% больше чем Петербург")