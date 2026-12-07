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

        if discount is None:
            continue

        if discount < DISCOUNT_THRESHOLD:
            continue

        savings = reference_price - min_price

        matching_items.append(
            {
                "name": name,
                "price": min_price,
                "reference": reference_price,
                "savings": savings,
                "discount": discount,
                "link": item_page
            }
        )

    matching_items.sort(
        key=lambda x: x["discount"],
        reverse=True
    )

    print(f"Found {len(matching_items)} deals")

    if not matching_items:
        print("No deals found")
        return

    email_body = (
        "🚨 SKINPORT DEAL DIGEST 🚨\n\n"
        f"Total deals found: {len(matching_items)}\n\n"
    )

    for idx, item in enumerate(matching_items, start=1):

        email_body += (
            f"{idx}.\n"
            f"{item['name']}\n\n"
            f"Price: €{item['price']:.2f}\n"
            f"Reference Price: €{item['reference']:.2f}\n"
            f"Savings: €{item['savings']:.2f}\n"
            f"Discount: {item['discount']:.2%}\n\n"
            f"Item Page:\n"
            f"{item['link']}\n\n"
            f"{'=' * 50}\n\n"
        )

    send_email(email_body)

    print(
        f"Email sent with {len(matching_items)} deals"
    )


if __name__ == "__main__":
    try:
        scan()

    except Exception as e:
        print("ERROR:", e)
        raise
