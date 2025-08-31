import os

import aiohttp
import asyncio
from dotenv import load_dotenv

load_dotenv()

regions_url = os.getenv("REGIONS_URL")
headers = {"accept": os.getenv("HEADER_ACCEPT")}
region_header_name = os.getenv("HEADER_REGION_NAME")
popular_items_url = os.getenv("POPULAR_ITEMS_URL")


# Функция для проверки популярных товаров в конкретном регионе
async def is_response_empty(session, region_id):
    params = {"regionId": region_id, "limit": 12, "offset": 0}
    custom_headers = headers.copy()
    custom_headers[region_header_name] = str(region_id)

    try:
        async with session.get(popular_items_url, headers=custom_headers, params=params, ssl=False) as response:
            if response.status == 200:
                data = await response.json()
                return not bool(data) or data == []
            else:
                print(f"Ошибка при запросе для региона ID {region_id}: {response.status}", flush=True)
                return True
    except Exception as e:
        print(f"Ошибка при запросе для региона ID {region_id}: {e}", flush=True)
        return True


# Основная асинхронная функция
async def main():
    async with aiohttp.ClientSession() as session:
        # Получаем список всех регионов
        async with session.get(regions_url, headers=headers, ssl=False) as response:
            regions_data = await response.json()

        # Список всех регионов с их ID и названиями
        all_regions = [(region["regionId"], region["name"]) for letter_group in regions_data for region in
                       letter_group["regions"]]

        # Создаём задачи для асинхронной проверки всех регионов
        tasks = [is_response_empty(session, region_id) for region_id, city_name in all_regions]
        results = await asyncio.gather(*tasks)

        # Разделяем регионы на две группы
        empty_responses = [(region_id, city_name) for (region_id, city_name), result in zip(all_regions, results) if
                           result]
        non_empty_responses = [(region_id, city_name) for (region_id, city_name), result in zip(all_regions, results) if
                               not result]

        # Вывод и сохранение результатов
        print("Начинаем проверку популярных товаров...", flush=True)
        for region_id, city_name in empty_responses:
            print(f"Регион ID {region_id}: пустой ({city_name})", flush=True)
        for region_id, city_name in non_empty_responses:
            print(f"Регион ID {region_id}: с данными ({city_name})", flush=True)

        # Сохранение результатов в файл
        with open("docs/Популярные_товары_асинхронка.txt", "w") as file:
            file.write("Регионы с пустыми ответами:\n")
            for region_id, city_name in empty_responses:
                file.write(f"{region_id} - {city_name}\n")

            file.write("\nРегионы с данными:\n")
            for region_id, city_name in non_empty_responses:
                file.write(f"{region_id} - {city_name}\n")


# Запуск асинхронного основного процесса
if __name__ == "__main__":
    asyncio.run(main())
