
from dataclasses import dataclass

@dataclass(frozen=True)
class MQTTConfig:
    # Use a local Mosquitto broker (localhost) by default.
    # For quick testing without installing Mosquitto, you can switch to the
    # public test broker: host="test.mosquitto.org", port=1883.
    host: str = "localhost"
    port: int = 1883
    topic: str = "scitech/demo/sensors"
    qos: int = 1
    # seconds between sensor readings
    publish_interval_s: float = 1.5

CONFIG = MQTTConfig()
