import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
df = pd.read_csv(BASE_DIR / "data" / "processed" / "vacancies_clean.csv")
df_sal = df[df["salary_avg"].notna()].copy()

# ── График 1: медианная зарплата по категориям ──────────────────
cat_salary = (
    df_sal.groupby("category")["salary_avg"]
    .median()
    .reset_index()
    .sort_values("salary_avg")
)

fig1 = px.bar(
    cat_salary,
    x="salary_avg",
    y="category",
    orientation="h",
    title="Медианная зарплата по специальностям (₽)",
    labels={"salary_avg": "Медианная зарплата, ₽", "category": ""},
    color="salary_avg",
    color_continuous_scale="Blues",
    text=cat_salary["salary_avg"].apply(lambda x: f"{int(x):,}".replace(",", " ")),
)
fig1.update_traces(textposition="outside")
fig1.update_layout(coloraxis_showscale=False, height=450)
fig1.show()

# ── График 2: зарплата аналитиков по опыту ──────────────────────
exp_order = ["Нет опыта", "От 1 года до 3 лет", "От 3 до 6 лет", "Более 6 лет"]
analysts = df_sal[df_sal["category"] == "Аналитик"].copy()
analysts["experience"] = pd.Categorical(analysts["experience"], categories=exp_order, ordered=True)

exp_salary = (
    analysts.groupby("experience", observed=True)["salary_avg"]
    .median()
    .reset_index()
)

fig2 = px.bar(
    exp_salary,
    x="experience",
    y="salary_avg",
    title="Зарплата аналитиков по уровню опыта (₽)",
    labels={"salary_avg": "Медианная зарплата, ₽", "experience": "Опыт"},
    color="salary_avg",
    color_continuous_scale="Teal",
    text=exp_salary["salary_avg"].apply(lambda x: f"{int(x):,}".replace(",", " ")),
)
fig2.update_traces(textposition="outside")
fig2.update_layout(coloraxis_showscale=False, height=420)
fig2.show()

# ── График 3: топ-15 навыков аналитиков ─────────────────────────
analyst_skills = df[df["category"] == "Аналитик"]["skills"].dropna()

all_skills = []
for s in analyst_skills:
    all_skills.extend([x.strip() for x in str(s).split(",") if x.strip()])

top_skills = (
    pd.Series(all_skills)
    .value_counts()
    .head(15)
    .reset_index()
)
top_skills.columns = ["skill", "count"]
top_skills = top_skills.sort_values("count")

fig3 = px.bar(
    top_skills,
    x="count",
    y="skill",
    orientation="h",
    title="Топ-15 навыков в вакансиях аналитиков",
    labels={"count": "Количество упоминаний", "skill": ""},
    color="count",
    color_continuous_scale="Purples",
    text="count",
)
fig3.update_traces(textposition="outside")
fig3.update_layout(coloraxis_showscale=False, height=520)
fig3.show()

# ── График 4: Москва vs Петербург ───────────────────────────────
cities = ["Москва", "Санкт-Петербург"]
city_data = (
    analysts[analysts["city"].isin(cities)]
    .groupby(["city", "experience"], observed=True)["salary_avg"]
    .median()
    .reset_index()
)
city_data["experience"] = pd.Categorical(
    city_data["experience"], categories=exp_order, ordered=True
)
city_data = city_data.sort_values("experience")

fig4 = px.bar(
    city_data,
    x="experience",
    y="salary_avg",
    color="city",
    barmode="group",
    title="Зарплата аналитиков: Москва vs Санкт-Петербург",
    labels={"salary_avg": "Медианная зарплата, ₽", "experience": "Опыт", "city": "Город"},
    color_discrete_map={"Москва": "#1f77b4", "Санкт-Петербург": "#ff7f0e"},
)
fig4.update_layout(height=440)
fig4.show()

print("Все графики построены!")