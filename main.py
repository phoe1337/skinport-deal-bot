import requests

from config import (
    WATCHLIST,
    TARGET_FINISHES,
    DISCOUNT_THRESHOLD
)

from notifier import send_email
from analyzer import calculate_discount


def fetch_market():
    response = requests.get(
        "https://api.skinport.com/v1/items",
        params={
            "app_id": 730,
            "currency": "EUR"
        },
        headers={
            "Accept-Encoding": "br"
        },
        timeout=30
    )

    response.raise_for_status()
    return response.json()


def knife_match(name):
    return any(
        knife.lower() in name.lower()
        for knife in WATCHLIST
    )


def finish_match(name):
    return any(
        finish.lower() in name.lower()
        for finish in TARGET_FINISHES
    )


def scan():

    items = fetch_market()

    print(f"Loaded {len(items)} items")

    matching_items = []

    for item in items:

        name = item.get("market_hash_name")

        if not name:
            continue

        if not knife_match(name):
            continue

        if not finish_match(name):
            continue

        # StatTrak kizárása
        if "StatTrak" in name:
            continue

        # MW Doppler kizárása
        if "Doppler" in name and "(Minimal Wear)" in name:
            continue

        # MW Marble Fade kizárása
        if "Marble Fade" in name and "(Minimal Wear)" in name:
            continue

        min_price = item.get("min_price")
        reference_price = item.get("suggested_price")
        item_page = item.get("item_page")

        if min_price is None:
            continue

        if reference_price is None:
            continue

        discount = calculate_discount(
            min_price,
            reference_price
        )

       
