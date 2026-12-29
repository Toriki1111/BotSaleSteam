import requests


def get_top_deals():
    url = "https://www.cheapshark.com/api/1.0/deals?storeID=1&upperPrice=50"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()
