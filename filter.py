import requests
from lxml import html
import json

url = "https://buyplastic.com/transparent-colored-cast-acrylic-plexiglass-sheet/"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(url, headers=headers)

tree = html.fromstring(response.text)

filters = {
    "Color": {},
    "Thickness": {},
    "Nominal Size": {}
}

#  COLORS 

color_labels = tree.xpath(
    '//label[contains(@class,"form-option-swatch")]'
)

for label in color_labels:

    option_id = label.get("data-product-attribute-value")

    text = label.xpath('.//span[@class="swatch-label"]/text()')

    if text:
        filters["Color"][text[0].strip()] = option_id

#  THICKNESS 

thickness_labels = tree.xpath(
    '//label[contains(@for,"attribute_rectangle__642")]'
)

for label in thickness_labels:

    option_id = label.get("data-product-attribute-value")

    text = label.xpath('.//span[@class="form-option-variant"]/text()')

    if text:
        filters["Thickness"][text[0].strip()] = option_id

#  SIZE 

size_labels = tree.xpath(
    '//label[contains(@for,"attribute_rectangle__640")]'
)

for label in size_labels:

    option_id = label.get("data-product-attribute-value")

    text = label.xpath('.//span[@class="form-option-variant"]/text()')

    if text:
        filters["Nominal Size"][text[0].strip()] = option_id

#  SAVE 

with open("filters.json", "w", encoding="utf-8") as f:
    json.dump(filters, f, indent=4, ensure_ascii=False)

print("saved")