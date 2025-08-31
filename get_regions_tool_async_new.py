import os

import aiohttp
import asyncio

from dotenv import load_dotenv

load_dotenv()

regions_url = os.getenv("NEW_REGIONS_URL")
popular_items_url = os.getenv("POPULAR_ITEMS_URL")
token = os.getenv("TOKEN")
headers_popular_items = {"accept": os.getenv("HEADER_ACCEPT")}
region_header_name = os.getenv("HEADER_REGION_NAME")

headers_regions = {
    "accept": "application/json",
    "Authorization": f"Bearer {token}"
}



async def is_response_empty(session, region_id):
    params = {"regionId": region_id, "limit": 12, "offset": 0}
    custom_headers = headers_popular_items.copy()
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


async def main():
    async with aiohttp.ClientSession() as session:
        async with session.get(regions_url, headers=headers_regions, ssl=False) as response:
            regions_data = await response.json()

        all_regions = [(region["regionId"], region["name"]) for city_group in regions_data["cities"] for region in
                       city_group["regions"]]

        tasks = [is_response_empty(session, region_id) for region_id, city_name in all_regions]
        results = await asyncio.gather(*tasks)

        empty_responses = [(region_id, city_name) for (region_id, city_name), result in zip(all_regions, results) if
                           result]
        non_empty_responses = [(region_id, city_name) for (region_id, city_name), result in zip(all_regions, results) if
                               not result]

        print("Начинаем проверку популярных товаров...", flush=True)
        for region_id, city_name in empty_responses:
            print(f"Регион ID {region_id}: пустой ({city_name})", flush=True)
        for region_id, city_name in non_empty_responses:
            print(f"Регион ID {region_id}: с данными ({city_name})", flush=True)

        with open("docs/Популярные_товары_асинхронка.txt", "w") as file:
            file.write("Регионы с пустыми ответами:\n")
            for region_id, city_name in empty_responses:
                file.write(f"{region_id} - {city_name}\n")
            file.write("\nРегионы с данными:\n")
            for region_id, city_name in non_empty_responses:
                file.write(f"{region_id} - {city_name}\n")


if __name__ == "__main__":
    asyncio.run(main())
