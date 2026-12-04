import time
import requests
from config import WATCHLIST, DISCOUNT_THRESHOLD
from notifier import send_telegram
from analyzer import calculate_discount

already_reported = set()

def fetch_market():
    response = requests.get("https://api.skinport.com/v1/items", params={"app_id":730,"currency":"EUR"}, headers={"Accept-Encoding":"br"}, timeout=30)
    response.raise_for_status()
    return response.json()

def scan():
    items = fetch_market()
    for item in items:
        name = item.get("market_hash_name")
        if name not in WATCHLIST:
            continue
        min_price = item.get("min_price")
        mean_price = item.get("mean_price")
        if min_price is None or mean_price is None:
            continue
        discount = calculate_discount(min_price, mean_price)
        if discount is None or discount < DISCOUNT_THRESHOLD:
            continue
        key = f"{name}:{min_price}"
        if key in already_reported:
            continue
        already_reported.add(key)
        msg = f"🚨 DEAL FOUND\n\n{name}\n\nPrice: €{min_price}\nAverage: €{mean_price}\nDiscount: {round(discount*100,2)}%"
        print(msg)
        send_telegram(msg)

if __name__ == "__main__":
    while True:
        try:
            scan()
        except Exception as e:
            print("ERROR:", e)
        time.sleep(300)
