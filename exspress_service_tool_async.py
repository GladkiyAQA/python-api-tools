import aiohttp
import asyncio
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


# Асинхронная функция для получения списка всех регионов и их regionId
async def get_regions(session):
    async with session.get(regions_url, headers=headers, ssl=False) as response:
        if response.status == 200:
            regions_data = await response.json()
            region_ids = []
            for letter in regions_data:
                for region in letter['regions']:
                    region_ids.append(region['regionId'])
            return region_ids
        else:
            print(f"Ошибка при получении регионов: {response.status}")
            return []


# Асинхронная функция для получения популярных товаров по региону
async def get_popular_items(session, region_id):
    params = {"regionId": region_id, "limit": 12, "offset": 0}
    custom_headers = {**headers, region_header_name: str(region_id)}

    async with session.get(popular_items_url, headers=custom_headers, params=params, ssl=False) as response:
        if response.status == 200:
            items_data = await response.json()
            item_ids = [item['itemId'] for item in items_data]
            return item_ids
        else:
            print(f"Ошибка при получении товаров для региона {region_id}: {response.status}")
            return []


# Асинхронная функция для проверки наличия товара
async def check_item_availability(session, item_id, region_id):
    params = {"itemId": item_id, "regionId": region_id}
    custom_headers = {**headers, region_header_name: str(region_id)}

    async with session.get(item_card_url, headers=custom_headers, params=params, ssl=False) as response:
        if response.status == 200 and await response.json():
            return True
        else:
            return False


# Асинхронная функция для проверки экспресс сервиса
async def check_express_service(session, item_id, region_id):
    url = f"{express_service_url}/{item_id}"
    params = {"regionId": region_id}
    custom_headers = {**headers, region_header_name: str(region_id)}

    async with session.get(url, headers=custom_headers, params=params, ssl=False) as response:
        if response.status == 404:
            return False
        elif response.status == 200:
            return True
        else:
            print(f"Ошибка при проверке экспресс сервиса для товара {item_id} в регионе {region_id}: {response.status}")
            return None


# Асинхронная функция для записи результатов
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


# Асинхронная функция обработки региона
async def process_region(session, region_id, regions_with_es, regions_without_es):
    item_ids = await get_popular_items(session, region_id)
    if not item_ids:
        print(f"Нет товаров для региона {region_id}, пропускаем.")
        return

    for item_id in item_ids:
        if await check_item_availability(session, item_id, region_id):
            print(f"Найден валидный товар {item_id} в регионе {region_id}")
            express_service_available = await check_express_service(session, item_id, region_id)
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


# Основная функция
async def main():
    async with aiohttp.ClientSession() as session:
        region_ids = await get_regions(session)
        print(f"Всего регионов: {len(region_ids)}")

        regions_with_es = []
        regions_without_es = []

        tasks = [
            asyncio.create_task(process_region(session, region_id, regions_with_es, regions_without_es))
            for region_id in region_ids
        ]

        await asyncio.gather(*tasks)

        write_results_to_file(regions_with_es, regions_without_es)


# Запуск
if __name__ == "__main__":
    asyncio.run(main())
