import socketio
import time

TARGET_FINISHES = [
    "Doppler",
    "Gamma Doppler",
    "Marble Fade",
    "Slaughter",
    "Crimson Web"
]

sio = socketio.Client(
    serializer="msgpack",
    timestamp_requests=False
)


def finish_match(name):
    return any(
        finish.lower() in name.lower()
        for finish in TARGET_FINISHES
    )


@sio.event
def connect():

    print("CONNECTED")

    sio.emit(
        "saleFeedJoin",
        {
            "currency": "EUR",
            "locale": "en",
            "appid": 730
        }
    )

    print("JOINED SALE FEED")


@sio.on("saleFeed")
def on_sale_feed(data):

    if data.get("eventType") != "listed":
        return

    listings = data.get("sales", [])

    for listing in listings:

        market_name = listing.get(
            "marketName",
            ""
        )

        if "Knife" not in market_name:
            continue

        if not finish_match(market_name):
            continue

        print("\n" + "=" * 80)

        print("MARKET NAME:")
        print(market_name)

        print("\nURL:")
        print(listing.get("url"))

        print("\nSALE ID:")
        print(listing.get("saleId"))

        print("\nSHORT ID:")
        print(listing.get("shortId"))

        print("\nPRODUCT ID:")
        print(listing.get("productId"))

        print("\nASSET ID:")
        print(listing.get("assetId"))

        print("\nITEM ID:")
        print(listing.get("itemId"))

        print("\nVERSION:")
        print(listing.get("version"))

        print("\nPRICE:")
        print(listing.get("salePrice"))

        print("\nREFERENCE:")
        print(listing.get("referencePrice"))

        print("=" * 80)


@sio.event
def disconnect():
    print("DISCONNECTED")


print("STARTING FEED DEBUG")

sio.connect(
    "https://skinport.com",
    transports=["websocket"]
)

time.sleep(120)

sio.disconnect()

print("DEBUG FINISHED")
