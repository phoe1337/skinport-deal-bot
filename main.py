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
        if price > MAX_PRICE_EUR:
            continue

        version = item.get("version")
        quantity = item.get("quantity")
        item_page = item.get("item_page")
        market_page = item.get("market_page")

        discount = calculate_discount(
            price,
            reference
        )

        savings = reference - price

        score = (
            discount * 100
            + savings / 100
        )

        key = f"{name}|{version}"

        current_state[key] = {
            "price": price
        }

        deals.append(
            {
                "name": name,
                "version": version,
                "quantity": quantity,
                "price": price,
                "reference": reference,
                "discount": discount,
                "savings": savings,
                "item_page": item_page,
                "market_page": market_page,
                "score": score
            }
        )

        if key not in history:
            continue

        old_price = history[key]["price"]

        if price >= old_price:
            continue

        drop_eur = old_price - price

        drop_pct = calculate_price_drop(
            old_price,
            price
        )

        if (
            drop_eur < MIN_PRICE_DROP_EUR
            and
            drop_pct < MIN_PRICE_DROP_PCT
        ):
            continue

        drops.append(
            {
                "name": name,
                "version": version,
                "old_price": old_price,
                "new_price": price,
                "drop_eur": drop_eur,
                "drop_pct": drop_pct
            }
        )

    save_history(current_state)

    deals.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    report = "📊 SKINPORT KNIFE REPORT\n\n"

    report += "TOP DEALS\n\n"

    for idx, deal in enumerate(
        deals[:TOP_RESULTS],
        start=1
    ):

        report += (
            f"{idx}. {deal['name']}\n"
            f"Version: {deal['version']}\n"
            f"Price: €{deal['price']:.2f}\n"
            f"Reference: €{deal['reference']:.2f}\n"
            f"Savings: €{deal['savings']:.2f}\n"
            f"Discount: {deal['discount']:.2%}\n"
            f"Listings: {deal['quantity']}\n\n"
            f"Item Page:\n{deal['item_page']}\n\n"
            f"Market Page:\n{deal['market_page']}\n\n"
        )

    if drops:

        report += "\n🔥 PRICE DROPS\n\n"

        drops.sort(
            key=lambda x: x["drop_eur"],
            reverse=True
        )

        for drop in drops[:10]:

            report += (
                f"{drop['name']}\n"
                f"Version: {drop['version']}\n"
                f"Old: €{drop['old_price']:.2f}\n"
                f"New: €{drop['new_price']:.2f}\n"
                f"Drop: €{drop['drop_eur']:.2f}\n"
                f"Drop %: {drop['drop_pct']:.2%}\n\n"
            )

    print("EMAIL LENGTH:", len(report))

    send_email(report)


if __name__ == "__main__":
    scan()
