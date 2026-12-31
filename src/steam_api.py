import requests


def get_top_deals():
    url = "https://www.cheapshark.com/api/1.0/deals?storeID=1&upperPrice=50"
    response = requests.get(
        url,
        headers={"User-Agent": "BotSaleSteam/1.0 (+https://github.com/Toriki1111/BotSaleSteam)"},
        timeout=15,
    )
    response.raise_for_status()
    deals = response.json()
    if not isinstance(deals, list):
        raise ValueError("Expected a list of deals from CheapShark")
    return deals
