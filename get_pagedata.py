import requests


def request(url):

    headers = {
        'User-Agent': 'Mozilla/5.0',
    }

    response = requests.get(url, headers=headers)

    print("STATUS :", response.status_code)

    if response.status_code == 200:

        html = response.text

        # save html file
        # with open("onepage.html", "w", encoding="utf-8") as f:
        #     f.write(html)

        # print("HTML file saved")

        return html

    return ""


# html = gel(
#     'https://buyplastic.com/transparent-colored-cast-acrylic-plexiglass-sheet/'
# )