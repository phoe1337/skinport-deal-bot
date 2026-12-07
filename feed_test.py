import socketio
import time

sio = socketio.Client(
    serializer="msgpack",
    timestamp_requests=False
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

    event_type = data.get("eventType")

    print("\n========================")
    print("EVENT:", event_type)

    sales = data.get("sales", [])

    print(f"SALES COUNT: {len(sales)}")

    for sale in sales[:5]:
        print("--------------------------------")
        print(sale)

    print("========================\n")


@sio.event
def disconnect():
    print("DISCONNECTED")


print("Starting feed test...")

sio.connect(
    "https://skinport.com",
    transports=["websocket"]
)

time.sleep(60)

print("Stopping test...")

sio.disconnect()
