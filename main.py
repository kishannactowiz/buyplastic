import requests
import json
from itertools import product
from db import *

from lxml import html
import requests

product_url = "https://buyplastic.com/transparent-colored-cast-acrylic-plexiglass-sheet/"

response = requests.get(product_url)

tree = html.fromstring(response.text)

product_id = tree.xpath('//input[@name="product_id"]/@value')[0]

print(product_id)

#  LOAD FILTERS 

create_table()

with open("filters.json", "r", encoding="utf-8") as f:
    filters = json.load(f)

colors = filters["Color"]
thicknesses = filters["Thickness"]
sizes = filters["Nominal Size"]

# ---------------- API ----------------

url = "https://buyplastic.com/remote/v1/product-attributes/211"

headers = {
    "User-Agent": "Mozilla/5.0",
    "X-Requested-With": "XMLHttpRequest"
}

all_products = []

# ---------------- COMBINATIONS ----------------

all_combinations = product(
    colors.items(),
    thicknesses.items(),
    sizes.items()
)

for color, thickness, size in all_combinations:

    color_name, color_id = color
    thickness_name, thickness_id = thickness
    size_name, size_id = size

    payload = {
        "attribute[639]": color_id,
        "attribute[642]": thickness_id,
        "attribute[640]": size_id,
        "action": "add",
        "product_id": "211"
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            data=payload
        )

        data = response.json()["data"]

        formatted_price = data["price"]["without_tax"]["formatted"]

        price_value = data["price"]["without_tax"]["value"]


        cleaned_size = (
            size_name
            .replace("x", "x")
            .replace('"', '')
            .strip()
        )

        cleaned_thickness = (
            thickness_name
            .replace('"', '')
            .strip()
        )

        cleaned_color = color_name.strip()

        product_data = {
            "product_id": payload["product_id"],
            "color": cleaned_color,
            "thickness": cleaned_thickness,
            "size": cleaned_size,
            "sku": data["sku"],
            "variant_id": data["variantId"],
            "formatted_price":formatted_price,
            "price":price_value,
            "stock": data["stock"]
        }

        print(product_data)
        insert_product(product_data)

        all_products.append(product_data)


    except Exception as e:
        print("FAILED:", payload)
        print(e)

# ---------------- SAVE ----------------

# with open("variants11.json", "w", encoding="utf-8") as f:
#     json.dump(all_products, f, indent=4)

# print("DONE")