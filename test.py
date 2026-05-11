import requests
from lxml import html
import re
import json
from itertools import product
from db import *



create_table()
#  PRODUCT URL 

product_url = "https://buyplastic.com/extruded-nylon-6-6-plastic-sheet/"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(product_url, headers=headers)
tree = html.fromstring(response.text)

#  PRODUCT ID 

product_id = tree.xpath('//input[@name="product_id"]/@value')[0]
print("PRODUCT ID:", product_id)

#  EXTRACT FILTERS 

filters = {}
attribute_names = {}

blocks = tree.xpath('//div[@data-product-attribute]')

for block in blocks:

    # get attribute name (Color, Thickness, Size)
    name = block.xpath('.//label[contains(@class,"form-label")]/text()')

    if not name:
        continue

    attr_name = name[0].replace(":", "").strip()

    # all options inside this block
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
#  BUILD STRUCTURE 

data = {
    "product_id": product_id,
    "filters": filters,
    "attribute_names": attribute_names
}

product_id = data["product_id"]
filters = data["filters"]
attribute_names = data["attribute_names"]

#  ATTRIBUTE IDS 

attribute_ids = list(filters.keys())

#  OPTION LISTS 

option_lists = [
    list(filters[attr_id].items())
    for attr_id in attribute_ids
]

#  COMBINATIONS 

all_combinations = product(*option_lists)

url = f"https://buyplastic.com/remote/v1/product-attributes/{product_id}"

for combo in all_combinations:

    payload = {
        "action": "add",
        "product_id": product_id
    }

    product_attr = {}

    for attr_id, option in zip(attribute_ids, combo):

        option_name, option_id = option

        payload[f"attribute[{attr_id}]"] = option_id

        attr_name = attribute_names.get(attr_id, attr_id)

        product_attr[attr_name] = option_name

    #  API CALL 

    response = requests.post(url, headers=headers, data=payload)

    json_data = response.json()
    variant = json_data["data"]

    #  CLEAN OUTPUT 

    final_product = {

        "product_id": product_id,
        "variant_id": variant["variantId"],
        "sku": variant["sku"],
        "formatted_price": variant["price"]["without_tax"]["formatted"],
        "price": variant["price"]["without_tax"]["value"],
        "stock": variant["stock"],
        "attributes": product_attr
    }
    insert_product(final_product)
    