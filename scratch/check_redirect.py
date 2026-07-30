import asyncio
from collector.config import WikiCollectorConfig
from collector.api import MediaWikiClient
import httpx

async def check():
    client = MediaWikiClient(WikiCollectorConfig())
    async with httpx.AsyncClient(headers=client.headers) as c:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": "Category:Cybersecurity",
            "format": "json"
        }
        resp = await c.get("https://en.wikipedia.org/w/api.php", params=params)
        data = resp.json()
        print(data)

asyncio.run(check())
