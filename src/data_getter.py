
import asyncio
import aiohttp
from aiohttp_socks import ProxyConnector

from bs4 import BeautifulSoup

import config
from storage import VirusDataStruct


async def fetch_hantascan() -> dict[str, int]:

    if config.PROXY:
        connector = ProxyConnector.from_url(config.PROXY)
        http_session = aiohttp.ClientSession(connector=connector)
    else:
        http_session = aiohttp.ClientSession()

    async with http_session as session:
        async with session.get("https://hantascan.com") as response:
            html = await response.text()

    soup = BeautifulSoup(html, "lxml")
    cards = soup.find_all("div", class_="rounded-2xl")

    stats: dict[str, int] = {}

    for card in cards: 
        label = card.find("p", class_="text-[10px]")
        
        value = card.find("p", class_="text-2xl")
        
        if label and value:
            stats[label.text.strip().lower()] = int(value.text.strip())

    return stats


async def get_virus_data() -> VirusDataStruct:
    hantascan_data = await fetch_hantascan()
    
    return VirusDataStruct(**hantascan_data)

if __name__ == "__main__":
    asyncio.run(get_virus_data())
