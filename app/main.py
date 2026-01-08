import signal
import sys
import time

from .config import load_settings, write_log
from .publisher import KamstrupMqttPublisher
from .kamstrup_modbus import KamstrupMBusClient

def main():
    s = load_settings()

    write_log("Starting Kamstrup → MQTT publisher")
    write_log(
        f"MQTT: {s.mqtt_host}:{s.mqtt_port}, "
        f"prefix='{s.mqtt_prefix}', retain={s.mqtt_retain}, qos={s.mqtt_qos}, "
        f"interval={s.publish_interval}s"
    )

    kamstrup_client = KamstrupMBusClient(s)
    pub = KamstrupMqttPublisher(s)
    pub.connect()

    # Graceful shutdown → publish offline
    def shutdown(_signum=None, _frame=None):
        write_log("Shutting down, publishing OFFLINE ...")
        try:
            if pub.client and pub.client.is_connected():
                pub.publish_offline()
                pub.client.publish(pub.topic_bridge_availability(), s.avail_offline, qos=1, retain=True)
                time.sleep(0.2)
        except Exception as e:
            write_log(f"Failed to publish offline: {e}")

        pub.disconnect()
        sys.exit(0)

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    # Keep alive
    while True:
        try:
            data = kamstrup_client.read_simple()
            pub.publish(data)
        except Exception as e:
            write_log(f"Read/publish failed: {e}")

        time.sleep(s.publish_interval)

if __name__ == "__main__":
    main()
