import json
import os
import requests

from notifier import send_email
from analyzer import (
    calculate_discount,
    calculate_price_drop
)

from config import (
    TARGET_FINISHES,
    MIN_PRICE_DROP_EUR,
    MIN_PRICE_DROP_PCT,
    TOP_RESULTS,
    MAX_PRICE_EUR
)

HISTORY_FILE = "price_history.json"


def load_history():
    if not os.path.exists(HISTORY_FILE):
        return {}

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_history(data):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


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


def finish_match(name):

    return any(
        finish.lower() in name.lower()
        for finish in TARGET_FINISHES
    )


def is_knife(item):

    market_page = item.get("market_page", "")

    return "/market/knife/" in market_page.lower()


def scan():

    history = load_history()

    market = fetch_market()

    current_state = {}
    deals = []
    drops = []

    for item in market:

        if not is_knife(item):
            continue

        name = item.get("market_hash_name")

        if not name:
            continue

        if not finish_match(name):
            continue

        if "StatTrak" in name:
            continue

        if (
            "Doppler" in name
            and "(Minimal Wear)" in name
        ):
            continue

        if (
            "Marble Fade" in name
            and "(Minimal Wear)" in name
        ):
            continue

        price = item.get("min_price")
        reference = item.get("suggested_price")

        if price is None:
            continue

        if reference is None:
            continue

        # 1000 EUR feletti kések kizárása
        if price > MAX_PRICE_EUR
