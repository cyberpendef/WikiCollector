import wikipediaapi
import asyncio

wiki_wiki = wikipediaapi.Wikipedia(
    language="en",
    user_agent="MyApp/1.0"
)

async def print_categorymembers(categorymembers, level=0, max_level=10):

    for c in categorymembers.values():
        if "Category:" in c.title:
            print("%s %s (ns: %d)" % (">" * (level + 1), c.title, c.ns))
        if (c.ns == wikipediaapi.Namespace.CATEGORY and level < max_level):
            await print_categorymembers(c.categorymembers,level + 1,max_level)

async def main():
    cat = wiki_wiki.page("Category:Computer_security")
    print("Category members")
    await print_categorymembers(cat.categorymembers)

asyncio.run(main())

"""
Example Output:
Category members
> Category:Computer security by country (ns: 14)
>> Category:Computer security in India (ns: 14)
>> Category:Computer security in Italy (ns: 14)
>> Category:Computer security in Pakistan (ns: 14)
>> Category:Computer security in Russia (ns: 14)
>>> Category:Computer- and telecom-related cases in Russia (ns: 14)
>>> Category:Russian cybercriminals (ns: 14)
>> Category:Computer security in the United Kingdom (ns: 14)
>>> Category:Cybercrime in the United Kingdom (ns: 14)
>>>> Category:British cybercriminals (ns: 14)
>>>> Category:Data laws of the United Kingdom (ns: 14)
>>> Category:GCHQ (ns: 14)
>>>> Category:GCHQ buildings and structures (ns: 14)
>>>> Category:GCHQ operations (ns: 14)
>>>> Category:GCHQ people (ns: 14)
>>>>> Category:GCHQ cryptographers (ns: 14)
>>>>> Category:Directors of the Government Communications Headquarters (ns: 14)
>>>> Category:UKUSA listening stations (ns: 14)
>> Category:Computer security in the United States (ns: 14)
> Category:Computer security conferences (ns: 14)
>> Category:Cryptography conferences (ns: 14)
>> Category:Hacker conventions (ns: 14)
>>> Category:Hacker camps (ns: 14)
> Category:Data security (ns: 14)
>> Category:Backup (ns: 14)
"""
