import os

import requests
from dotenv import load_dotenv

load_dotenv()

# URL для получения всех регионов
regions_url = os.getenv("REGIONS_URL")
headers = {"accept": os.getenv("HEADER_ACCEPT")}
region_header_name = os.getenv("HEADER_REGION_NAME")

# Получаем список всех регионов
response = requests.get(regions_url, headers=headers)
regions_data = response.json()

# URL для получения популярных товаров
popular_items_url = os.getenv("POPULAR_ITEMS_URL")


# Функция для проверки популярных товаров в конкретном регионе
def is_response_empty(region_id):
    params = {"regionId": region_id, "limit": 12, "offset": 0}
    custom_headers = headers.copy()
    custom_headers[region_header_name] = str(region_id)
    response = requests.get(popular_items_url, headers=custom_headers, params=params)

    if response.status_code == 200:
        data = response.json()
        return not bool(data) or data == []
    else:
        print(f"Ошибка при запросе для региона ID {region_id}: {response.status_code}", flush=True)
        return True  # В случае ошибки считаем ответ пустым для упрощения


# Список всех регионов с их ID и названиями
all_regions = [(region["regionId"], region["name"]) for letter_group in regions_data for region in
               letter_group["regions"]]

# Разделяем регионы на две группы: с пустыми ответами и с непустыми
empty_responses = []
non_empty_responses = []

print("Начинаем проверку популярных товаров...", flush=True)
for region_id, city_name in all_regions:
    if is_response_empty(region_id):
        empty_responses.append((region_id, city_name))
        print(f"Регион ID {region_id}: пустой ({city_name})", flush=True)
    else:
        non_empty_responses.append((region_id, city_name))
        print(f"Регион ID {region_id}: с данными ({city_name})", flush=True)

# Сохранение результатов в файл
with open("docs/Популярные_товары.txt", "w") as file:
    file.write("Регионы с пустыми ответами:\n")
    for region_id, city_name in empty_responses:
        file.write(f"{region_id} - {city_name}\n")

    file.write("\nРегионы с данными:\n")
    for region_id, city_name in non_empty_responses:
        file.write(f"{region_id} - {city_name}\n")

print("Регионы с пустыми ответами:", empty_responses)
print("Регионы с данными:", non_empty_responses)
