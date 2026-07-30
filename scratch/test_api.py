import asyncio
import httpx

async def test_category_members():
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "categorymembers",
        "cmtitle": "Category:Computer_security",
        "cmlimit": "50",
        "format": "json"
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        data = response.json()
        for member in data["query"]["categorymembers"]:
            print(member["title"], member["ns"])

if __name__ == "__main__":
    asyncio.run(test_category_members())
