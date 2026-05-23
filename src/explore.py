import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Найдём CSV-файл в папке data/raw автоматически
csv_files = list(RAW_DIR.glob("*.csv"))
print("Найденные файлы:", csv_files)

# Загружаем первый найденный файл
df = pd.read_csv(csv_files[0], encoding="utf-8")

print("\n--- Размер датасета ---")
print(f"Строк: {len(df)}, Колонок: {len(df.columns)}")

print("\n--- Названия колонок ---")
print(df.columns.tolist())

print("\n--- Первые 3 строки ---")
print(df.head(3))

print("\n--- Типы данных ---")
print(df.dtypes)