from db import conn, cursor
from get_pagedata import request
from lxml import html
from db import *

create_table_product_links()
# 1. Get categories from DB
def get_categories():
    cursor.execute("SELECT name, url FROM categories")
    return cursor.fetchall()


# 2. Extract products from HTML
def extract_products(page_html):
    tree = html.fromstring(page_html)

    products = tree.xpath("//div[@class='card-body']//h3[@class='card-title']//a")

    result = []

    for p in products:
        name = p.text_content().strip()
        url = p.get("href")

        if name and url:
            result.append((name, url))

    return result


# 3. MAIN SCRAPER FLOW
categories = get_categories()

for cat_name, cat_url in categories:
    print("\nCATEGORY:", cat_name)

    try:
        page_html = request(cat_url)

        products = extract_products(page_html)

        for name, url in products:
            insert_product(name, url)
            print("Saved:", name)

        # for name, url in products:
        #     print("  PRODUCT:", name, url)

    except Exception as e:
        print("ERROR:", e)