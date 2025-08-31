import os

import requests
from dotenv import load_dotenv

load_dotenv()

# URLs и заголовки
regions_url = os.getenv("REGIONS_URL")
catalogue_url = os.getenv("CATALOGUE_URL")
headers = {"accept": os.getenv("HEADER_ACCEPT")}
region_header_name = os.getenv("HEADER_REGION_NAME")


# Функция проверки пустоты каталога
def is_catalogue_empty(region_id):
    response = requests.get(catalogue_url, headers={region_header_name: str(region_id)}, params={"regionId": region_id})
    if response.status_code != 200:
        print(f"Регион ID {region_id}: ошибка, статус-код {response.status_code}", flush=True)
        return True
    return not response.json()

# Получение данных о регионах
def fetch_regions():
    try:
        response = requests.get(regions_url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"Ошибка при запросе регионов: {e}", flush=True)
        return []

# Основной код
regions_data = fetch_regions()
пустые_ответы = []
ответы_с_данными = []

print("Начинаем проверку данных...", flush=True)
for group in regions_data:
    for region in group.get("regions", []):
        region_id = region.get("regionId")
        city_name = region.get("name")

        if not region_id or not city_name:
            print(f"Пропуск региона с неполными данными: {region}", flush=True)
            continue

        if is_catalogue_empty(region_id):
            пустые_ответы.append((region_id, city_name))
            print(f"Регион ID {region_id} ({city_name}): пустой", flush=True)
        else:
            ответы_с_данными.append((region_id, city_name))
            print(f"Регион ID {region_id} ({city_name}): с данными", flush=True)

# Сохранение результата в файл
with open("Каталог.txt", "w") as файл:
    файл.write("Регионы с пустыми ответами:\n")
    for region_id, city_name in пустые_ответы:
        файл.write(f"{region_id} - {city_name}\n")

    файл.write("\nРегионы с данными:\n")
    for region_id, city_name in ответы_с_данными:
        файл.write(f"{region_id} - {city_name}\n")
