import os

import aiohttp
import asyncio
import ssl

from dotenv import load_dotenv

load_dotenv()

# URLs и заголовки
regions_url = os.getenv("REGIONS_URL")
catalogue_url = os.getenv("CATALOGUE_URL")
headers = {"accept": os.getenv("HEADER_ACCEPT")}
region_header_name = os.getenv("HEADER_REGION_NAME")



# Асинхронная функция проверки пустоты каталога
async def is_catalogue_empty(session, region_id):
    try:
        async with session.get(catalogue_url, headers={region_header_name: str(region_id)},
                               params={"regionId": region_id}) as response:
            if response.status != 200:
                print(f"Регион ID {region_id}: ошибка, статус-код {response.status}", flush=True)
                return True
            data = await response.json()
            return not data
    except Exception as e:
        print(f"Ошибка при запросе каталога для региона ID {region_id}: {e}", flush=True)
        return True


# Асинхронная функция получения данных о регионах
async def fetch_regions(session):
    try:
        async with session.get(regions_url, headers=headers) as response:
            response.raise_for_status()
            return await response.json()
    except Exception as e:
        print(f"Ошибка при запросе регионов: {e}", flush=True)
        return []


# Основная асинхронная функция
async def main():
    # Создание SSL-контекста с игнорированием проверки сертификатов
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(ssl=ssl_context)) as session:
        # Получение данных о регионах
        regions_data = await fetch_regions(session)

        пустые_ответы = []
        ответы_с_данными = []

        print("Начинаем проверку данных...", flush=True)

        # Создание задач для проверки пустоты каталога
        tasks = []
        for group in regions_data:
            for region in group.get("regions", []):
                region_id = region.get("regionId")
                city_name = region.get("name")

                if not region_id or not city_name:
                    print(f"Пропуск региона с неполными данными: {region}", flush=True)
                    continue

                # Создание задачи проверки пустоты каталога
                tasks.append((region_id, city_name, is_catalogue_empty(session, region_id)))

        # Выполнение всех задач и получение результатов
        results = await asyncio.gather(*(task[2] for task in tasks))

        # Обработка результатов
        for (region_id, city_name), result in zip([(task[0], task[1]) for task in tasks], results):
            if result:
                пустые_ответы.append((region_id, city_name))
                print(f"Регион ID {region_id} ({city_name}): пустой", flush=True)
            else:
                ответы_с_данными.append((region_id, city_name))
                print(f"Регион ID {region_id} ({city_name}): с данными", flush=True)

        # Сохранение результата в файл
        with open("docs/Каталог асинхронка.txt", "w") as файл:
            файл.write("Регионы с пустыми ответами:\n")
            for region_id, city_name in пустые_ответы:
                файл.write(f"{region_id} - {city_name}\n")

            файл.write("\nРегионы с данными:\n")
            for region_id, city_name in ответы_с_данными:
                файл.write(f"{region_id} - {city_name}\n")


# Запуск асинхронного основного процесса
if __name__ == "__main__":
    asyncio.run(main())
