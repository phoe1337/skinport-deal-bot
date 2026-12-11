import json
import os
import requests

from notifier import send_email

from analyzer import (
    calculate_discount,
    calculate_price_drop,
    shorten_version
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
        ) as file:

            return json.load(file)

    except Exception:

        return {}


def save_history(data):

    with open(
        HISTORY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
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


def fetch_sales_history(names):

    if not names:
        return {}

    response = requests.get(
        "https://api.skinport.com/v1/sales/history",
        params={
            "app_id": 730,
            "currency": "EUR",
            "market_hash_name": ",".join(names)
        },
        headers={
            "Accept-Encoding": "br"
        },
        timeout=30
    )

    response.raise_for_status()

    history = {}

    for item in response.json():

        # csak a normál aggregált history kell
        if item.get("version") is None:

            history[
                item["market_hash_name"]
            ] = item

    return history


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


def build_deals(history):

    market = fetch_market()

    deals = []
    drops = []

    current_state = {}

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

        if price > MAX_PRICE_EUR:
            continue

        version = shorten_version(
            item.get("version")
        )

        quantity = item.get(
            "quantity"
        )

        market_page = item.get(
            "market_page"
        )

        discount = calculate_discount(
            price,
            reference
        )

        savings = (
            reference - price
        )

        score = (
            discount * 200
            + savings / 100
        )

        key = (
            f"{name}|{version}"
        )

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
                "discount": discount,
                "savings": savings,
                "quantity": quantity,
                "market_page": market_page,
                "score": score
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
                "old_price": old_price,
                "new_price": price,
                "drop_eur": drop_eur,
                "drop_pct": drop_pct,
                "market_page": market_page
            }
        )

    return deals, drops, current_state


def build_report(
    deals,
    drops,
    sales_history
):

    report = []

    report.append(
        "📊 SKINPORT KNIFE REPORT"
    )

    report.append("")

    report.append(
        f"Qualified Deals: {len(deals)}"
    )

    report.append(
        f"Price Drops: {len(drops)}"
    )

    report.append("")

    report.append(
        "🔥 TOP DEALS"
    )

    report.append("")

    medals = [
        "🥇",
        "🥈",
        "🥉"
    ]

    for idx, deal in enumerate(
        deals[:TOP_RESULTS]
    ):

        history_data = sales_history.get(
            deal["name"]
        )

        avg_7d = None
        avg_30d = None
        volume_30d = None

        if history_data:

            avg_7d = (
                history_data
                .get("last_7_days", {})
                .get("avg")
            )

            avg_30d = (
                history_data
                .get("last_30_days", {})
                .get("avg")
            )

            volume_30d = (
                history_data
                .get("last_30_days", {})
                .get("volume")
            )

        badge = (
            medals[idx]
            if idx < 3
            else f"#{idx + 1}"
        )

        report.append(
            f"{badge} {deal['name']}"
        )

        report.append(
            f"({deal['version']})"
        )

        report.append("")

        report.append(
            f"Current €{deal['price']:.0f}"
        )

        report.append(
            f"Reference €{deal['reference']:.0f}"
        )

        report.append(
            f"7d Avg €{avg_7d:.0f}"
            if avg_7d
            else "7d Avg N/A"
        )

        report.append(
            f"30d Avg €{avg_30d:.0f}"
            if avg_30d
            else "30d Avg N/A"
        )

        report.append("")

        report.append(
            f"Save vs Ref €{deal['savings']:.0f} ({deal['discount']:.1%})"
        )

        report.append(
            f"Qty: {deal['quantity']}"
        )

        report.append(
            f"30d Sales: {volume_30d}"
            if volume_30d
            else "30d Sales: N/A"
        )

        report.append("")

        report.append("Market:")

        report.append(
            deal["market_page"]
        )

        report.append("")

        report.append(
            "────────────────────"
        )

        report.append("")

    if drops:

        drops.sort(
            key=lambda x: x["drop_eur"],
            reverse=True
        )

        report.append(
            "📉 PRICE DROPS"
        )

        report.append("")

        for drop in drops[:10]:

            history_data = sales_history.get(
                drop["name"]
            )

            avg_7d = None
            avg_30d = None
            volume_30d = None

            if history_data:

                avg_7d = (
                    history_data
                    .get("last_7_days", {})
                    .get("avg")
                )

                avg_30d = (
                    history_data
                    .get("last_30_days", {})
                    .get("avg")
                )

                volume_30d = (
                    history_data
                    .get("last_30_days", {})
                    .get("volume")
                )

            report.append(
                f"{drop['name']}"
            )

            report.append(
                f"({drop['version']})"
            )

            report.append("")

            report.append(
                f"€{drop['old_price']:.0f} → €{drop['new_price']:.0f}"
            )

            report.append(
                f"▼ €{drop['drop_eur']:.0f} ({drop['drop_pct']:.1%})"
            )

            report.append("")

            report.append(
                f"7d Avg €{avg_7d:.0f}"
                if avg_7d
                else "7d Avg N/A"
            )

            report.append(
                f"30d Avg €{avg_30d:.0f}"
                if avg_30d
                else "30d Avg N/A"
            )

            report.append(
                f"30d Sales: {volume_30d}"
                if volume_30d
                else "30d Sales: N/A"
            )

            report.append("")

            report.append(
                "Market:"
            )

            report.append(
                drop["market_page"]
            )

            report.append("")

            report.append(
                "────────────────────"
            )

            report.append("")

    return "\n".join(report)


def scan():

    history = load_history()

    deals, drops, current_state = build_deals(
        history
    )

    save_history(
        current_state
    )

    deals.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    top_names = list(
        {
            d["name"]
            for d in deals[:TOP_RESULTS]
        }
    )

    sales_history = fetch_sales_history(
        top_names
    )

    report = build_report(
        deals,
        drops,
        sales_history
    )

    send_email(
        report
    )


if __name__ == "__main__":
    scan()
