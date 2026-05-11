from get_pagedata import *


from lxml import html
import json

data = request("https://buyplastic.com/transparent-colored-cast-acrylic-plexiglass-sheet/")

tree = html.fromstring(data)

result = {}

# flexible matching
wanted_fields = ["color", "thickness", "nominal size"]

groups = tree.xpath("//div[@data-product-attribute]")

for group in groups:

    label_text = group.xpath(
        ".//label[contains(@class,'form-label')]//text()[normalize-space()][1]"
    )

    if not label_text:
        continue

    label = label_text[0].strip().replace(":", "")
    lower_label = label.lower()

    # match Color / Color Grade / Color-Grade etc.
    if not any(field in lower_label for field in wanted_fields):
        continue

    items = []

    options = group.xpath(".//input[@type='radio']")

    for opt in options:

        name = opt.xpath("./@name")
        value = opt.xpath("./@value")

        items.append({
            "name": name[0] if name else "",
            "value": value[0] if value else ""
        })

    result[label] = items

print(json.dumps(result, indent=2))