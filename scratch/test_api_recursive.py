import asyncio
from collector.config import WikiCollectorConfig
from collector.api import MediaWikiClient

async def test():
    config = WikiCollectorConfig()
    client = MediaWikiClient(config)
    category = await client.fetch_category_recursive("Category:Malware", max_depth=1)
    print(f"Title: {category.title}")
    print(f"Subcategories count: {len(category.subcategories)}")
    print(f"Articles count: {len(category.articles)}")
    if category.articles:
        print(f"Sample articles: {category.articles[:5]}")

if __name__ == "__main__":
    asyncio.run(test())
