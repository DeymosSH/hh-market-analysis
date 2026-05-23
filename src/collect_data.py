import requests
import pandas as pd
import time
from pathlib import Path

# Корень проекта — папка выше src/
BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)  # создаст папки если нет


def get_vacancies(query, max_pages=20):
    all_vacancies = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json",
        "Accept-Language": "ru-RU,ru;q=0.9",
    }

    for page in range(max_pages):
        params = {
            "text": query,
            "per_page": 20,
            "page": page,
            "area": 113,
            "currency": "RUR",
        }

        response = requests.get(
            "https://api.hh.ru/vacancies",
            headers=headers,
            params=params
        )

        if response.status_code != 200:
            print(f"Ошибка запроса: {response.status_code}")
            break

        data = response.json()
        vacancies = data.get("items", [])

        if not vacancies:
            print(f"Данные закончились на странице {page}")
            break

        all_vacancies.extend(vacancies)
        print(f"Страница {page + 1}: +{len(vacancies)} вакансий "
              f"(всего {len(all_vacancies)})")

        time.sleep(0.5)

    return all_vacancies


def parse_vacancy(vacancy):
    salary = vacancy.get("salary")

    return {
        "id": vacancy["id"],
        "name": vacancy["name"],
        "company": vacancy["employer"]["name"],
        "city": vacancy.get("area", {}).get("name"),
        "salary_from": salary["from"] if salary else None,
        "salary_to": salary["to"] if salary else None,
        "salary_currency": salary["currency"] if salary else None,
        "experience": vacancy.get("experience", {}).get("name"),
        "url": vacancy["alternate_url"],
    }


if __name__ == "__main__":
    print("Собираем вакансии...")
    print(f"Сохраняем в: {RAW_DIR}")

    raw = get_vacancies("data analyst", max_pages=20)

    if not raw:
        print("Вакансии не найдены — проверь интернет-соединение")
    else:
        parsed = [parse_vacancy(v) for v in raw]
        df = pd.DataFrame(parsed)

        output_path = RAW_DIR / "vacancies_raw.csv"
        df.to_csv(output_path, index=False, encoding="utf-8-sig")

        print(f"\nГотово! Собрано вакансий: {len(df)}")
        print(f"Файл сохранён: {output_path}")
        print(df.head())