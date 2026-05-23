import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --- Настройка страницы ---
st.set_page_config(
    page_title="Анализ IT-рынка hh.ru",
    page_icon="📊",
    layout="wide"
)

# --- Загрузка данных ---
BASE_DIR = Path(__file__).parent.parent

@st.cache_data
def load_data():
    df = pd.read_csv(BASE_DIR / "data" / "processed" / "vacancies_clean.csv")
    return df

df = load_data()
df_sal = df[df["salary_avg"].notna()].copy()

# --- Заголовок ---
st.title("📊 Анализ IT-рынка труда hh.ru")
st.caption("Данные: 48 000+ вакансий, октябрь–декабрь 2021")

# --- Метрики вверху ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Всего вакансий", f"{len(df):,}".replace(",", " "))
col2.metric("С указанной зарплатой", f"{len(df_sal):,}".replace(",", " "))
col3.metric("Медиана (аналитик)", "125 000 ₽")
col4.metric("Москва vs Питер", "+30%")

st.divider()

# --- Боковая панель с фильтрами ---
st.sidebar.header("Фильтры")

categories = sorted(df["category"].unique())
selected_cats = st.sidebar.multiselect(
    "Специальности",
    options=categories,
    default=categories
)

cities = sorted(df["city"].dropna().unique())
selected_cities = st.sidebar.multiselect(
    "Города",
    options=cities,
    default=["Москва", "Санкт-Петербург"]
)

exp_order = ["Нет опыта", "От 1 года до 3 лет", "От 3 до 6 лет", "Более 6 лет"]
selected_exp = st.sidebar.multiselect(
    "Опыт работы",
    options=exp_order,
    default=exp_order
)

# --- Применяем фильтры ---
mask = (
    df_sal["category"].isin(selected_cats) &
    df_sal["city"].isin(selected_cities) &
    df_sal["experience"].isin(selected_exp)
)
filtered = df_sal[mask]

st.caption(f"Показано вакансий с зарплатой: {len(filtered):,}".replace(",", " "))

# --- Графики ---
col_left, col_right = st.columns(2)

with col_left:
    cat_sal = (
        filtered.groupby("category")["salary_avg"]
        .median().reset_index()
        .sort_values("salary_avg")
    )
    fig1 = px.bar(
        cat_sal, x="salary_avg", y="category", orientation="h",
        title="Медианная зарплата по специальностям",
        labels={"salary_avg": "₽", "category": ""},
        color="salary_avg", color_continuous_scale="Blues",
    )
    fig1.update_layout(coloraxis_showscale=False, height=380)
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    analysts = filtered[filtered["category"] == "Аналитик"].copy()
    if len(analysts) > 0:
        analysts["experience"] = pd.Categorical(
            analysts["experience"], categories=exp_order, ordered=True
        )
        exp_sal = (
            analysts.groupby("experience", observed=True)["salary_avg"]
            .median().reset_index()
        )
        fig2 = px.bar(
            exp_sal, x="experience", y="salary_avg",
            title="Зарплата аналитиков по опыту",
            labels={"salary_avg": "₽", "experience": ""},
            color="salary_avg", color_continuous_scale="Teal",
        )
        fig2.update_layout(coloraxis_showscale=False, height=380)
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("Нет данных для выбранных фильтров")

# --- Навыки ---
st.subheader("Топ навыков у аналитиков")
analyst_skills = df[df["category"] == "Аналитик"]["skills"].dropna()
all_skills = []
for s in analyst_skills:
    all_skills.extend([x.strip() for x in str(s).split(",") if x.strip()])

top_n = st.slider("Сколько навыков показать", 5, 30, 15)
top_skills = (
    pd.Series(all_skills).value_counts()
    .head(top_n).reset_index()
)
top_skills.columns = ["skill", "count"]
top_skills = top_skills.sort_values("count")

fig3 = px.bar(
    top_skills, x="count", y="skill", orientation="h",
    labels={"count": "Упоминаний", "skill": ""},
    color="count", color_continuous_scale="Purples",
)
fig3.update_layout(coloraxis_showscale=False, height=500)
st.plotly_chart(fig3, use_container_width=True)

# --- Москва vs Питер ---
st.subheader("Москва vs Санкт-Петербург")
city_mask = df_sal["city"].isin(["Москва", "Санкт-Петербург"])
city_cat_mask = df_sal["category"].isin(selected_cats)
city_data = (
    df_sal[city_mask & city_cat_mask]
    .groupby(["city", "category"])["salary_avg"]
    .median().reset_index()
)
fig4 = px.bar(
    city_data, x="category", y="salary_avg", color="city",
    barmode="group",
    labels={"salary_avg": "₽", "category": "", "city": "Город"},
    color_discrete_map={"Москва": "#1f77b4", "Санкт-Петербург": "#ff7f0e"},
)
fig4.update_layout(height=420)
st.plotly_chart(fig4, use_container_width=True)