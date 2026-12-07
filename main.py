import requests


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

    print("STATUS:", response.status_code)

    print(
        "CONTENT TYPE:",
        response.headers.get("content-type")
    )

    print(
        "TEXT PREVIEW:"
    )

    print(response.text[:1000])

    response.raise_for_status()

    return response.json()


def scan():

    items = fetch_market()

    print(
        f"Loaded {len(items)} items"
    )


if __name__ == "__main__":

    try:

        scan()

    except Exception as e:

        print("ERROR:", e)

        raise
