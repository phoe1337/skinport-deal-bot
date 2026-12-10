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
        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            return json.load(f)

    except Exception:
        return {}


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

    market = fetch_market()

    current_state = {}

    deals = []
    drops = []

    for item in market:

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

        if price > MAX_PRICE_EUR:
            continue

        version = item.get("version")
        quantity = item.get("quantity")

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
            "price": price,
            "market_page": market_page
        }

        deals.append(
            {
                "name": name,
                "version": version,
                "price": price,
                "reference": reference,
                "savings": savings,
                "discount": discount,
                "quantity": quantity,
                "link": market_page,
                "score": score
            }
        )

        old = history.get(key)

        if not old:
            continue

        old_price = old["price"]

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
                "drop_pct": drop_pct,
                "link": market_page
            }
        )

    save_history(current_state)

    deals.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    report = []

    report.append(
        "📊 SKINPORT KNIFE REPORT\n"
    )

    report.append(
        "TOP DEALS\n"
    )

    report.append(
        "Knife | Ver | Price | Ref | Save | Disc | Qty"
    )

    report.append(
        "-" * 70
    )

    for d in deals[:TOP_RESULTS]:

        report.append(
            f"{d['name'][:25]} | "
            f"{str(d['version'])[:8]} | "
            f"€{d['price']:.0f} | "
            f"€{d['reference']:.0f} | "
            f"€{d['savings']:.0f} | "
            f"{d['discount']:.1%} | "
            f"{d['quantity']}"
        )

    report.append("")
    report.append("LINKS")

    for idx, d in enumerate(
        deals[:TOP_RESULTS],
        start=1
    ):

        report.append(
            f"{idx}. {d['name']}"
        )

        report.append(
            d["link"]
        )

        report.append("")

    if drops:

        drops.sort(
            key=lambda x: x["drop_eur"],
            reverse=True
        )

        report.append("")
        report.append(
            "🔥 PRICE DROPS"
        )

        report.append("")

        report.append(
            "Knife | Old | New | Drop € | Drop %"
        )

        report.append(
            "-" * 70
        )

        for d in drops[:10]:

            report.append(
                f"{d['name'][:25]} | "
                f"€{d['old_price']:.0f} | "
                f"€{d['new_price']:.0f} | "
                f"€{d['drop_eur']:.0f} | "
                f"{d['drop_pct']:.1%}"
            )

        report.append("")
        report.append("PRICE DROP LINKS")

        for d in drops[:10]:

            report.append(
                f"{d['name']}"
            )

            report.append(
                d["link"]
            )

            report.append("")

    email_text = "\n".join(report)

    print(
        "EMAIL LENGTH:",
        len(email_text)
    )

    send_email(
        email_text
    )


if __name__ == "__main__":
    scan()
