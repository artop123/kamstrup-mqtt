import os
from dataclasses import dataclass
from datetime import datetime

def write_log(message: str):
    time = datetime.now().isoformat(sep=" ", timespec="seconds")
    message = f"{time} {message}"
    print(message)

@dataclass(frozen=True)
class Settings:
    mqtt_host: str
    mqtt_port: int
    mqtt_user: str
    mqtt_pass: str
    mqtt_prefix: str
    mqtt_retain: bool
    mqtt_qos: int

    ha_discovery_prefix: str
    avail_online: str
    avail_offline: str

    port: str
    address: int
    baudrate: int
    bytesize: int
    parity: str
    stopbits: int
    timeout: float

    publish_interval: int


def load_settings() -> Settings:
    publish_interval = int(os.getenv("PUBLISH_INTERVAL", "60"))
    publish_interval = max(10, publish_interval)  # Minimum 10s
    
    return Settings(
        mqtt_host=os.getenv("MQTT_HOST", "localhost"),
        mqtt_port=int(os.getenv("MQTT_PORT", "1883")),
        mqtt_user=os.getenv("MQTT_USER", ""),
        mqtt_pass=os.getenv("MQTT_PASS", ""),
        mqtt_prefix=os.getenv("MQTT_PREFIX", "kamstrup"),
        mqtt_retain=os.getenv("MQTT_RETAIN", "false").lower() == "true",
        mqtt_qos=int(os.getenv("MQTT_QOS", "0")),
        ha_discovery_prefix=os.getenv("HA_DISCOVERY_PREFIX", "homeassistant"),
        avail_online=os.getenv("AVAIL_ONLINE", "online"),
        avail_offline=os.getenv("AVAIL_OFFLINE", "offline"),
        publish_interval=publish_interval,
        port=os.getenv("MBUS_PORT", "/dev/ttyUSB0"),
        address=int(os.getenv("MBUS_ADDRESS", "1")),
        baudrate=int(os.getenv("MBUS_BAUDRATE", "9600")),
        bytesize=int(os.getenv("MBUS_BYTESIZE", "8")),
        parity=os.getenv("MBUS_PARITY", "E"),
        stopbits=int(os.getenv("MBUS_STOPBITS", "1")),
        timeout=float(os.getenv("MBUS_TIMEOUT", "0.5")),
    )
