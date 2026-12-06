import requests

from config import (
    WATCHLIST,
    TARGET_FINISHES,
    DISCOUNT_THRESHOLD
)

from notifier import send_email
from analyzer import calculate_discount

already_reported = set()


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

        min_price = item.get("min_price")
        mean_price = item.get("mean_price")

        if min_price is None or mean_price is None:
            continue

        discount = calculate_discount(
            min_price,
            mean_price
        )

        if discount is None:
            continue

        matching_items.append({
            "name": name,
            "price": min_price,
            "average": mean_price,
            "discount": discount
        })

    matching_items.sort(
        key=lambda x: x["discount"],
        reverse=True
    )

    print(f"Found {len(matching_items)} matching knives")

    for item in matching_items[:20]:

        print(
            f"{item['name']} | "
            f"Price={item['price']} | "
            f"Average={item['average']} | "
            f"Discount={item['discount']:.2%}"
        )

    deals_sent = 0

    for item in matching_items:

        if item["discount"] < DISCOUNT_THRESHOLD:
            continue

        key = f"{item['name']}:{item['price']}"

        if key in already_reported:
            continue

        already_reported.add(key)

        message = (
            f"🚨 KNIFE DEAL FOUND\n\n"
            f"{item['name']}\n\n"
            f"Price: €{item['price']}\n"
            f"Average: €{item['average']}\n"
            f"Discount: {item['discount']:.2%}\n"
        )

        send_email(message)

        deals_sent += 1

        print(
            f"SENT -> "
            f"{item['name']} "
            f"({item['discount']:.2%})"
        )

    print(f"Total alerts sent: {deals_sent}")


if __name__ == "__main__":
    try:
        scan()

    except Exception as e:
        print("ERROR:", e)
        raise
