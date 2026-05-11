import requests
from lxml import html
import re
import gzip
import os
from itertools import product
from concurrent.futures import ThreadPoolExecutor

from db import (
    create_tables,
    get_products,
    insert_variant,
    mark_done,
    save_html_path,
    close_db
)


#  SAVE GZIP HTML 
def write_html_direct_gzip(html_data, name):

    folder = "html_pages"
    os.makedirs(folder, exist_ok=True)

    file_path = f"{folder}/{name}.html.gz"

    with gzip.open(file_path, "wt", encoding="utf-8") as f:
        f.write(html_data)

    return file_path


#  PROCESS PRODUCT 
def process_product(name, url):

    headers = {"User-Agent": "Mozilla/5.0"}

    r = requests.get(url, headers=headers, timeout=10)
    tree = html.fromstring(r.text)

    product_id = tree.xpath('//input[@name="product_id"]/@value')[0]

    filters = {}
    attribute_names = {}

    blocks = tree.xpath('//div[@data-product-attribute]')

    for block in blocks:

        attr_name = block.xpath('.//label[contains(@class,"form-label")]/text()')
        if not attr_name:
            continue

        attr_name = attr_name[0].replace(":", "").strip()

        options = block.xpath('.//label[@data-product-attribute-value]')

        for opt in options:

            option_id = opt.get("data-product-attribute-value")
            label_for = opt.get("for", "")

            match = re.search(r'_(\d+)_(\d+)$', label_for)
            if not match:
                continue

            attribute_id = match.group(1)

            text = ''.join(opt.xpath('.//text()')).strip()
            text = ' '.join(text.split())

            if attribute_id not in filters:
                filters[attribute_id] = {}

            filters[attribute_id][text] = option_id
            attribute_names[attribute_id] = attr_name


    attribute_ids = list(filters.keys())

    option_lists = [
        list(filters[attr_id].items())
        for attr_id in attribute_ids
    ]

    all_combinations = product(*option_lists)

    api_url = f"https://buyplastic.com/remote/v1/product-attributes/{product_id}"

    for combo in all_combinations:

        payload = {
            "action": "add",
            "product_id": product_id
        }

        product_attr = {}

        for attr_id, option in zip(attribute_ids, combo):

            option_name, option_id = option

            payload[f"attribute[{attr_id}]"] = option_id

            attr = attribute_names.get(attr_id, attr_id)
            product_attr[attr] = option_name


        try:
            res = requests.post(api_url, headers=headers, data=payload)
            data = res.json()
            variant = data["data"]

            final = {
                "product_name": name,
                "product_url": url,
                "product_id": product_id,
                "variant_id": variant["variantId"],
                "sku": variant["sku"],
                "formatted_price": variant["price"]["without_tax"]["formatted"],
                "price": variant["price"]["without_tax"]["value"],
                "stock": variant["stock"],
                "attributes": product_attr
            }

            insert_variant(final)
            print("Saved:", variant["variantId"])

        except Exception as e:
            print("Variant error:", e)


#  WORKER 
def worker(product):

    name, url = product

    print("\nSTART:", name)

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10)

        # save gzip HTML
        file_path = write_html_direct_gzip(r.text, name.replace(" ", "_"))

        # store path in DB
        save_html_path(url, file_path)

        # process variants
        process_product(name, url)

        # mark done
        mark_done(url)

        print("DONE:", name)

    except Exception as e:
        print("FAILED:", url, e)


#  MAIN 
if __name__ == "__main__":

    create_tables()

    products = get_products()

    with ThreadPoolExecutor(max_workers=5) as executor:
        executor.map(worker, products)

    close_db()