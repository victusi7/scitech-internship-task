"""
Scitech IoT & Edge – Take‑Home Assignment Solution
- Simulates sensor data (temperature & energy).
- Publishes to MQTT.
- Subscribes to the same topic and stores data locally as JSON Lines.

Run publisher + subscriber in one process (threads) for demo,
or run them separately by passing CLI flags.

Usage:
  python main.py --publisher
  python main.py --subscriber
  # or both together (default)
  python main.py
"""
import argparse
import threading
import time
import json
from typing import Any, Dict

from paho.mqtt.client import Client as MQTTClient
from paho.mqtt import client as mqtt

from config import CONFIG
from utils.models import generate_reading
from utils.storage import JSONLinesWriter

DATA_FILE = "data/sensor_readings.jsonl"

def start_publisher(stop_event: threading.Event, device_id: str = "edge-001"):
    client = MQTTClient(client_id=f"publisher-{device_id}", protocol=mqtt.MQTTv311)
    client.connect(CONFIG.host, CONFIG.port, keepalive=60)
    client.loop_start()
    try:
        while not stop_event.is_set():
            reading = generate_reading(device_id)
            payload = reading.to_json()
            client.publish(CONFIG.topic, payload=payload, qos=CONFIG.qos, retain=False)
            print(f"[PUB] {payload}")
            stop_event.wait(CONFIG.publish_interval_s)
    finally:
        client.loop_stop()
        client.disconnect()

def start_subscriber(stop_event: threading.Event):
    writer = JSONLinesWriter(DATA_FILE)
    client = MQTTClient(client_id="subscriber-storage", protocol=mqtt.MQTTv311)

    def on_connect(cl, userdata, flags, rc, properties=None):
        print(f"[SUB] Connected rc={rc}; subscribing to {CONFIG.topic}")
        cl.subscribe(CONFIG.topic, qos=CONFIG.qos)

    def on_message(cl, userdata, msg):
        try:
            payload = msg.payload.decode("utf-8")
            obj = json.loads(payload)
            writer.append(obj)
            print(f"[SUB] stored -> {obj}")
        except Exception as e:
            print(f"[SUB] parse/store error: {e}")

    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(CONFIG.host, CONFIG.port, keepalive=60)
    client.loop_start()
    try:
        while not stop_event.is_set():
            time.sleep(0.25)
    finally:
        client.loop_stop()
        client.disconnect()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--publisher", action="store_true", help="Run publisher only")
    parser.add_argument("--subscriber", action="store_true", help="Run subscriber only")
    parser.add_argument("--host", type=str, default=None, help="MQTT host (overrides config)")
    parser.add_argument("--port", type=int, default=None, help="MQTT port (overrides config)")
    parser.add_argument("--topic", type=str, default=None, help="MQTT topic (overrides config)")
    args = parser.parse_args()

    # allow quick overrides from CLI
    if args.host: object.__setattr__(CONFIG, "host", args.host)  # type: ignore
    if args.port: object.__setattr__(CONFIG, "port", args.port)  # type: ignore
    if args.topic: object.__setattr__(CONFIG, "topic", args.topic)  # type: ignore

    stop_event = threading.Event()

    # determine mode
    run_pub = args.publisher or not (args.publisher or args.subscriber)
    run_sub = args.subscriber or not (args.publisher or args.subscriber)

    threads = []
    if run_pub:
        t = threading.Thread(target=start_publisher, args=(stop_event,), daemon=True)
        t.start()
        threads.append(t)
    if run_sub:
        t = threading.Thread(target=start_subscriber, args=(stop_event,), daemon=True)
        t.start()
        threads.append(t)

    print(f"Running with broker={CONFIG.host}:{CONFIG.port}, topic='{CONFIG.topic}'")
    print("Press Ctrl+C to stop…")
    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        stop_event.set()
        for t in threads: t.join()
        print("Shutdown complete.")

if __name__ == "__main__":
    main()
