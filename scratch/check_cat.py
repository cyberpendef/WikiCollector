import asyncio
from collector.config import WikiCollectorConfig
from collector.api import MediaWikiClient

async def check():
    client = MediaWikiClient(WikiCollectorConfig())
    cat = await client.fetch_category_recursive("Category:Cybersecurity", max_depth=0)
    print(f"Cybersecurity: {len(cat.articles)}")

asyncio.run(check())
