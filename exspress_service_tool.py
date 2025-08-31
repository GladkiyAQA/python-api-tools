import os

import requests
from dotenv import load_dotenv

load_dotenv()

regions_url = os.getenv("NEW_REGIONS_URL")
service_url_template = os.getenv("SERVICE_URL_TEMPLATE")
headers = {"accept": os.getenv("HEADER_ACCEPT")}
region_header_name = os.getenv("HEADER_REGION_NAME")


def check_datas_services(region_id):
    custom_headers = headers.copy()
    custom_headers[region_header_name] = str(region_id)
    url = f"{service_url_template}?regionId={region_id}"
    response = requests.get(url, headers=custom_headers)

    if response.status_code == 404:
        print(f"Регион ID {region_id}: ошибка 404")
        return True

    if response.status_code != 200:
        print(f"Регион ID {region_id}: ошибка, статус-код {response.status_code}")
        return True

    data = response.json()
    return not data or data == []


response = requests.get(regions_url, headers=headers)
regions_data = response.json()

пустые_ответы = []
ответы_с_данными = []

for group in regions_data:
    for region in group["regions"]:
        region_id = region["regionId"]
        city_name = region["name"]

        if check_datas_services(region_id):
            пустые_ответы.append((region_id, city_name))
        else:
            ответы_с_данными.append((region_id, city_name))

print("Регионы с пустыми ответами:")
for region_id, city_name in пустые_ответы:
    print(f"{region_id} - {city_name}")
print("Регионы с данными:")
for region_id, city_name in ответы_с_данными:
    print(f"{region_id} - {city_name}")

# Сохранение результата в файл
with open("docs/Экспресс-сервисы.txt", "w") as файл:
    файл.write("Регионы с пустыми ответами:\n")
    for region_id, city_name in пустые_ответы:
        файл.write(f"{region_id} - {city_name}\n")

    файл.write("\nРегионы с данными:\n")
    for region_id, city_name in ответы_с_данными:
        файл.write(f"{region_id} - {city_name}\n")
