import json
import os
import requests

from config import (
    TARGET_FINISHES,
    MIN_PRICE_DROP_EUR,
    MIN_PRICE_DROP_PCT,
    TOP_RESULTS
)

from notifier import send_email
from analyzer import (
    calculate_discount,
    calculate_price_drop
)

HISTORY_FILE = "price_history.json"


def load_history():

    if not os.path.exists(HISTORY_FILE):
        return {}

    with open(
        HISTORY_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


def save_history(data):

    with open(
        HISTORY_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2
        )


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

    market_page = item.get(
        "market_page",
        ""
    )

    return "/market/knife/" in market_page.lower()


def scan():

    history = load_history()

    items = fetch_market()

    updated_history = {}

    drops = []
    current_deals = []

    for item in items:

        if not is_knife(item):
            continue

        name = item.get(
            "market_hash_name"
        )

        if not name:
            continue

        if not finish_match(name):
            continue

        if "StatTrak" in name:
            continue

        if (
            "Doppler" in name
            and
            "(Minimal Wear)" in name
        ):
            continue

        if (
            "Marble Fade" in name
            and
            "(Minimal Wear)" in name
        ):
            continue

        price = item.get(
            "min_price"
        )

        reference = item.get(
            "suggested_price"
        )

        if price is None:
            continue

        if reference is None:
            continue

        version = item.get(
            "version"
        )

        quantity = item.get(
            "quantity"
        )

        link = item.get(
            "item_page"
        )

        discount = calculate_discount(
            price,
            reference
        )

        savings = (
            reference - price
        )

        key = (
            f"{name}|{version}"
        )

        updated_history[key] = {
            "price": price
        }

        current_deals.append(
            {
                "name": name,
                "version": version,
                "quantity": quantity,
                "price": price,
                "reference": reference,
                "discount": discount,
                "savings": savings,
                "link": link,
                "score": (
                    discount * 100
                    +
                    savings / 100
                )
            }
        )

        old = history.get(key)

        if not old:
            continue

        old_price = old["price"]

        if price >= old_price:
            continue

        drop_eur = (
            old_price - price
        )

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
                "quantity": quantity,
                "old_price": old_price,
                "new_price": price,
                "drop_eur": drop_eur,
                "drop_pct": drop_pct,
                "reference": reference,
                "discount": discount,
                "link": link
            }
        )

    save_history(
        updated_history
    )

    current_deals.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    email = (
        "📊 SKINPORT KNIFE REPORT\n\n"
    )

    email += (
        "TOP MARKET DEALS\n\n"
    )

    for idx, item in enumerate(
        current_deals[:TOP_RESULTS],
        start=1
    ):

        email += (
            f"{idx}. {item['name']}\n"
            f"Version: {item['version']}\n"
            f"Price: €{item['price']:.2f}\n"
            f"Reference: €{item['reference']:.2f}\n"
            f"Savings: €{item['savings']:.2f}\n"
            f"Discount: {item['discount']:.2%}\n"
            f"Listings: {item['quantity']}\n"
            f"{item['link']}\n\n"
        )

    if drops:

        drops.sort(
            key=lambda x: x["drop_eur"],
            reverse=True
        )

        email += (
            "\n🔥 PRICE DROPS DETECTED\n\n"
        )

        for item in drops:

            email += (
                f"{item['name']}\n"
                f"Version: {item['version']}\n"
                f"Old Price: €{item['old_price']:.2f}\n"
                f"New Price: €{item['new_price']:.2f}\n"
                f"Drop: €{item['drop_eur']:.2f}\n"
                f"Drop %: {item['drop_pct']:.2%}\n\n"
            )

    send_email(email)


if __name__ == "__main__":

    try:
        scan()

    except Exception as e:

        print(
            "ERROR:",
            e
        )

        raise
