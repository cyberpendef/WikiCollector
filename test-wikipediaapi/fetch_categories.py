import wikipediaapi
wapi = wikipediaapi.Wikipedia(user_agent='Hidayat cyberpendef@gmail.com', language='en', extract_format=2)
def print_categorymembers(categorymembers, level=0, max_level=3):
    for c in categorymembers.values():
        if "Category:" in c.title:
            print("%s %s (ns: %d)" % (">" * (level + 1), c.title, c.ns))
        #else:
            #print("%s: %s (ns: %d)" % ("*" * (level + 1), c.title, c.ns))
            #print("---snipped---")
        if c.ns == wikipediaapi.Namespace.CATEGORY and level < max_level:
            print_categorymembers(c.categorymembers, level=level + 1, max_level=max_level)


cat = wapi.page("Category:Computer_security")
print("Category members: Category:Computer_security")
print_categorymembers(cat.categorymembers)

# Category members: Category:Physics
# * Statistical mechanics (ns: 0)
# * Category:Physical quantities (ns: 14)
# ** Refractive index (ns: 0)
# ** Vapor quality (ns: 0)
# ** Electric susceptibility (ns: 0)
# ** Specific weight (ns: 0)
# ** Category:Viscosity (ns: 14)
# *** Brookfield Engineering (ns: 0)
