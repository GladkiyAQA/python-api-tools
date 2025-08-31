import requests
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# URLs
regions_url = os.getenv("REGIONS_URL")
popular_items_url = os.getenv("POPULAR_ITEMS_URL")
item_card_url = os.getenv("ITEM_CARD_URL")
express_service_url = os.getenv("EXPRESS_SERVICE_URL")

# Headers
region_header_name = os.getenv("HEADER_REGION_NAME")
headers = {
    "accept": os.getenv("HEADER_ACCEPT")
}


# Функция для получения списка всех регионов и их regionId
def get_regions():
    response = requests.get(regions_url, headers=headers)
    if response.status_code == 200:
        regions_data = response.json()
        region_ids = []
        for letter in regions_data:
            for region in letter['regions']:
                region_ids.append(region['regionId'])
        return region_ids
    else:
        print(f"Ошибка при получении регионов: {response.status_code}")
        return []


# Функция для получения популярных товаров по региону
def get_popular_items(region_id):
    params = {"regionId": region_id, "limit": 12, "offset": 0}
    custom_headers = {**headers, region_header_name: str(region_id)}

    response = requests.get(popular_items_url, headers=custom_headers, params=params)
    if response.status_code == 200:
        items_data = response.json()
        item_ids = [item['itemId'] for item in items_data]
        return item_ids
    else:
        print(f"Ошибка при получении товаров для региона {region_id}: {response.status_code}")
        return []


# Функция для проверки наличия товара по itemId и regionId
def check_item_availability(item_id, region_id):
    params = {"itemId": item_id, "regionId": region_id}
    custom_headers = {**headers, region_header_name: str(region_id)}

    response = requests.get(item_card_url, headers=custom_headers, params=params)
    if response.status_code == 200 and response.json():
        return True
    else:
        return False


# Функция для проверки экспресс сервиса
def check_express_service(item_id, region_id):
    url = f"{express_service_url}/{item_id}"
    params = {"regionId": region_id}
    custom_headers = {**headers, region_header_name: str(region_id)}

    response = requests.get(url, headers=custom_headers, params=params)
    if response.status_code == 404:
        return False
    elif response.status_code == 200:
        return True
    else:
        print(f"Ошибка при проверке экспресс сервиса для товара {item_id} в регионе {region_id}: {response.status_code}")
        return None


# Функция для записи результатов в файл с сортировкой по regionId
def write_results_to_file(with_es, without_es):
    with_es_sorted = sorted(with_es, key=lambda x: x[0])
    without_es_sorted = sorted(without_es, key=lambda x: x[0])

    output_file = "docs/express_service_results.txt"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("Регионы и товары с доступным экспресс-сервисом:\n")
        for region, item in with_es_sorted:
            file.write(f"Регион: {region}, Товар: {item}\n")

        file.write("\nРегионы и товары без экспресс-сервиса:\n")
        for region, item in without_es_sorted:
            file.write(f"Регион: {region}, Товар: {item}\n")

    print(f"Результаты сохранены в файл '{output_file}'.")


# Основной процесс
if __name__ == "__main__":
    region_ids = get_regions()
    print(f"Всего регионов: {len(region_ids)}")

    regions_with_es = []
    regions_without_es = []

    for region_id in region_ids:
        item_ids = get_popular_items(region_id)
        if not item_ids:
            print(f"Нет товаров для региона {region_id}, пропускаем.")
            continue

        for item_id in item_ids:
            if check_item_availability(item_id, region_id):
                print(f"Найден валидный товар {item_id} в регионе {region_id}")
                express_service_available = check_express_service(item_id, region_id)
                if express_service_available:
                    print(f"Экспресс-сервис доступен для товара {item_id} в регионе {region_id}")
                    regions_with_es.append((region_id, item_id))
                else:
                    print(f"Экспресс-сервис недоступен для товара {item_id} в регионе {region_id}")
                    regions_without_es.append((region_id, item_id))
                break
            else:
                print(f"Товар {item_id} в регионе {region_id} недоступен.")
        print("-" * 50)

    write_results_to_file(regions_with_es, regions_without_es)
