from app.publisher import KamstrupMqttPublisher
from app.config import Settings

def test_topic_helpers():
    s = Settings(
        mqtt_host="localhost",
        mqtt_port=1883,
        mqtt_user="",
        mqtt_pass="",
        mqtt_retain=True,
        mqtt_qos=1,
        ha_discovery_prefix="homeassistant",
        avail_online="online",
        avail_offline="offline",
        mqtt_prefix="kamstrup",
        port="/dev/ttyUSB0",
        address=123,
        baudrate=9600,
        bytesize=8,
        parity="E",
        stopbits=1,
        timeout=0.5,
        publish_interval=-5,
    )
    pub = KamstrupMqttPublisher(s)
    assert (
        pub.topic_bridge_availability()
        == "kamstrup/bridge/availability"
    )
    assert (
        pub.topic_availability()
        == "kamstrup/123/availability"
    )
    assert (
        pub.topic_json()
        == "kamstrup/123/json"
    )
    