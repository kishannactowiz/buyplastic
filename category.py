from get_pagedata import request
from lxml import html
from db import *

create_table_category()
url = "https://buyplastic.com/materials/"

# data = request(url)
with open("category.html","r",encoding="utf-8") as f:
    data = f.read()

tree = html.fromstring(data)
#print(data)


categories = tree.xpath("//ul[@id='navPages-86']//li/a")

for c in categories:
    name = c.text.strip()
    url = c.get("href")
    insert_category(name, url)

    
# url = tree.xpath("//ul[@id='navPages-86']//a/@href")
# name = tree.xpath("//ul[@id='navPages-86']//a/text()")
# # print(category_links)

# insert_category(name,url)