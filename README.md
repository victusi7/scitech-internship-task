# Scitech Industries – IoT & Edge Computing Assignment (Solution)

This repo implements a **simple IoT data pipeline** in Python:

- ✅ Simulates **sensor data** (temperature °C and energy W)
- ✅ **Publishes** data to an **MQTT broker**
- ✅ **Subscribes** to the same topic
- ✅ **Stores** received data locally as **JSON Lines** (`data/sensor_readings.jsonl`)
- ✅ Clean, modular code with docstrings
- 🟡 Bonus: **AWS IoT Core** publisher example (TLS certs)

---

## Project Layout

```
.
├── main.py                 # Publisher + Subscriber (threads) or run separately via flags
├── config.py               # Central config (broker, topic, QoS, interval)
├── utils/
│   ├── models.py           # SensorReading dataclass + simulator
│   └── storage.py          # JSONLinesWriter helper
├── data/                   # Collected data (created at runtime)
├── bonus/
│   └── aws_iot_publisher.py# Optional: publish to AWS IoT Core over TLS
└── requirements.txt        # Dependencies (paho-mqtt)
```

---

## How to Run

### 0) Install deps
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 1) Start an MQTT broker

**Option A (local mosquitto - recommended)**  
- Linux/macOS: `brew install mosquitto` or `apt install mosquitto`
- Start: `mosquitto -v` (defaults to `localhost:1883`)

**Option B (public test broker for quick demo)**  
No install needed. Use `test.mosquitto.org:1883` by passing flags when running.

### 2) Run the pipeline

Run **both publisher & subscriber in one process** (threads):
```bash
python main.py
```

Run **publisher only**:
```bash
python main.py --publisher
```

Run **subscriber only**:
```bash
python main.py --subscriber
```

Override broker/topic quickly (e.g. public broker):
```bash
python main.py --host test.mosquitto.org --port 1883 --topic scitech/demo/sensors
```

Data is stored at:
```
data/sensor_readings.jsonl    # one JSON object per line
```

Example line:
```json
{"device_id":"edge-001","ts":1700000000.01,"temperature_c":27.5,"energy_w":165.2}
```

---

## Assumptions

- MQTT QoS **1** is sufficient (at-least-once delivery).
- Local or public MQTT broker available at port **1883** (no auth for demo).
- Data durability is good enough with a simple **JSONL** file for this assignment.
- For production, consider batching, retries, log rotation, and schema validation.

---

## Bonus – AWS IoT Core

`bonus/aws_iot_publisher.py` shows how to publish to **AWS IoT Core** with TLS.
You’ll need:
- AWS IoT **endpoint** (e.g., `xxxxx-ats.iot.ap-south-1.amazonaws.com`)
- Thing **cert** + **private key**
- **AmazonRootCA1.pem**

Run:
```bash
python bonus/aws_iot_publisher.py --endpoint <endpoint> --cert cert.pem.crt --key private.pem.key --root-ca AmazonRootCA1.pem --topic scitech/demo/sensors
```

---

## Libraries / Tools Used
- [paho-mqtt](https://pypi.org/project/paho-mqtt/) – MQTT client

---

## Screenshots / Output (sample)

Publisher log:
```
[PUB] {"device_id": "edge-001", "ts": 1700000000.12, "temperature_c": 26.9, "energy_w": 171.77}
```

Subscriber log:
```
[SUB] stored -> {'device_id': 'edge-001', 'ts': 1700000000.12, 'temperature_c': 26.9, 'energy_w': 171.77}
```

JSONL file (`data/sensor_readings.jsonl`):
```
{"device_id":"edge-001","ts":1700000000.12,"temperature_c":26.9,"energy_w":171.77}
```

---

## Notes on Code Quality

- Type hints & docstrings included
- Separation of concerns: **simulation**, **MQTT**, **storage**
- CLI flags for easy testing
- Safe shutdown on Ctrl+C

---

**Author:** Your Name  
**Email:** your.email@example.com


### 📸 Screenshots
Publisher Output:
![Publisher](screenshots/publisher_output.png)

Subscriber Output:
![Subscriber](screenshots/subscriber_output.png)

Data File:
![Data File](screenshots/data_file.png)
