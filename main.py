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
        timeout=30,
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

    # TESZT EMAIL
    send_email(
        "Skinport Bot Test\n\n"
        "Ha ezt megkapod, az email küldés működik."
    )

    items = fetch_market()

    print(f"Loaded {len(items)} items")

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

        print(
            f"{name} | "
            f"Price={min_price} | "
            f"Mean={mean_price} | "
            f"Discount={discount:.2%}"
        )

        if discount < DISCOUNT_THRESHOLD:
            continue

        key = f"{name}:{min_price}"

        if key in already_reported:
            continue

        already_reported.add(key)

        msg = (
            f"🚨 KNIFE DEAL FOUND\n\n"
            f"{name}\n\n"
            f"Price: €{min_price}\n"
            f"Average: €{mean_price}\n"
            f"Discount: {discount:.2%}\n"
        )

        print(msg)

        send_email(msg)


if __name__ == "__main__":
    try:
        scan()

    except Exception as e:
        print("ERROR:", e)
        raise
