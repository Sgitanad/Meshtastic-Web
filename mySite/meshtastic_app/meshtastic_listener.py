import os
import sys
import time

# =============================
# DJANGO BOOTSTRAP (MUST BE FIRST)
# =============================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mySite.settings")

import django
django.setup()

# =============================
# NOW safe to import Django things
# =============================

from django.utils.timezone import now
from pubsub import pub
from meshtastic.serial_interface import SerialInterface
from meshtastic_app.models import LoRaMessage, ThermalData, Node

# =============================
# CONFIG
# =============================
PORT = "COM4"
MY_NODE_ID = None

# =============================
# SAVE TEXT MESSAGE
# =============================
def save_message(direction, sender, channel, text):
    LoRaMessage.objects.create(
        direction=direction,
        sender=sender,
        channel=channel,
        message=text
    )

# =============================
# SAVE NODE INFO
# =============================
def save_node(packet):
    node_id = packet.get("fromId")
    decoded = packet.get("decoded", {})
    user = decoded.get("user", {})

    Node.objects.update_or_create(
        node_id=node_id,
        defaults={
            "user": user.get("longName", "Unknown"),
            "hardware": user.get("hwModel", "Unknown"),
            "battery": str(user.get("batteryLevel", "N/A")),
            "snr": packet.get("snr"),
            "last_heard": now()
        }
    )

    print(f"🟢 Node updated: {node_id}")

# =============================
# RECEIVE PACKET
# =============================
def on_receive(packet, interface):
    decoded = packet.get("decoded")
    if not decoded:
        return

    port = decoded.get("portnum")
    sender_id = packet.get("fromId", "Unknown")

    # 📡 TEXT MESSAGE
    if port == "TEXT_MESSAGE_APP":
        text = decoded.get("payload", b"").decode("utf-8", errors="ignore")
        channel = packet.get("channel", 0)
        direction = "TX" if sender_id == MY_NODE_ID else "RX"
        save_message(direction, sender_id, channel, text)
        print(f"📡 {direction} | {sender_id} | {text}")

    # 🌡 TELEMETRY
    elif port == "TELEMETRY_APP":
        env = decoded.get("environmentMetrics")
        if env:
            ThermalData.objects.create(
                node_id=sender_id,

                temperature=env.get("temperature"),
                humidity=env.get("relativeHumidity"),
                pressure=env.get("barometricPressure"),

                gas=env.get("gasResistance"),
                iaq=env.get("iaq"),
                dew_point=env.get("dewPoint"),

                timestamp=now()
            )

            print(
                f"🌡 Telemetry | {sender_id} | "
                f"T={env.get('temperature')} "
                f"H={env.get('relativeHumidity')} "
                f"P={env.get('barometricPressure')}"
            )

    # 🟢 NODE INFO
    elif port == "NODEINFO_APP":
        save_node(packet)

# =============================
# MAIN
# =============================
def main():
    global MY_NODE_ID

    print("🔌 Connecting to Heltec V3...")

    try:
        iface = SerialInterface(devPath=PORT)
        node = iface.getMyNodeInfo()
        MY_NODE_ID = node["user"]["id"]

        print("✅ Connected")
        print("🆔 My Node ID:", MY_NODE_ID)

    except Exception as e:
        print("❌ Connection failed:", e)
        return

    pub.subscribe(on_receive, "meshtastic.receive")

    print("📡 Listening for packets...")
    while True:
        time.sleep(1)

if __name__ == "__main__":
    main()
