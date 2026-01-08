import json
import paho.mqtt.client as mqtt
from typing import Optional
from .config import Settings, write_log

class KamstrupMqttPublisher:
    def __init__(self, settings: Settings):
        self.s = settings
        self.client: Optional[mqtt.Client] = None

    # ---------- Topic helpers ----------
    def topic_json(self) -> str:
        return f"{self.s.mqtt_prefix}/{self.s.address}/json"

    def topic_availability(self) -> str:
        return f"{self.s.mqtt_prefix}/{self.s.address}/availability"

    def topic_bridge_availability(self) -> str:
        return f"{self.s.mqtt_prefix}/bridge/availability"

    # ---------- HA Discovery ----------
    def publish_ha_discovery(self):
        base_json_topic = self.topic_json()
        avail_topic = self.topic_availability()

        device = {
            "identifiers": [f"kamstrup_multical"],
            "name": f"Kamstrup Multical",
            "manufacturer": "Kamstrup",
            "model": "Kamstrup Multical",
        }

        sensors = {
            # --- Energy ---
            "energy": {
                "name": "Energy",
                "value_template": "{{ (value_json.energy_wh | default(0) | float / 1000) | round(3) }}",
                "unit": "kWh",
                "device_class": "energy",
                "state_class": "total_increasing",
            },
            "energy_2": {
                "name": "Energy 2",
                "value_template": "{{ (value_json.energy_wh_2 | default(0) | float / 1000) | round(3) }}",
                "unit": "kWh",
                "device_class": "energy",
                "state_class": "total_increasing",
            },

            # --- Power ---
            "power": {
                "name": "Power",
                "value_template": "{{ value_json.power_w | default(0) | float | round(0) }}",
                "unit": "W",
                "device_class": "power",
                "state_class": "measurement",
            },

            # --- Temperatures ---
            "flow_temperature": {
                "name": "Flow temperature",
                "value_template": "{{ value_json.flow_temperature_c | default(0) | float | round(2) }}",
                "unit": "°C",
                "device_class": "temperature",
                "state_class": "measurement",
            },
            "return_temperature": {
                "name": "Return temperature",
                "value_template": "{{ value_json.return_temperature_c | default(0) | float | round(2) }}",
                "unit": "°C",
                "device_class": "temperature",
                "state_class": "measurement",
            },
            "temperature_difference": {
                "name": "Temperature difference",
                "value_template": "{{ value_json.temperature_difference_k | default(0) | float | round(2) }}",
                "unit": "°C",
                "device_class": "temperature",
                "state_class": "measurement",
            },

            # --- Flow / Volume ---
            "volume_flow": {
                "name": "Volume flow",
                "value_template": "{{ value_json.volume_flow_m3_h | default(0) | float | round(3) }}",
                "unit": "m³/h",
                "device_class": None,
                "state_class": "measurement",
            },
            "volume": {
                "name": "Volume",
                "value_template": "{{ value_json.volume_m3 | default(0) | float | round(3) }}",
                "unit": "m³",
                "device_class": "volume",
                "state_class": "total_increasing",
            },

            # --- On time ---
            "on_time": {
                "name": "On time",
                "value_template": "{{ value_json.on_time_seconds | default(0) | int }}",
                "unit": "s",
                "device_class": "duration",
                "state_class": "total_increasing",
            },
            "on_time_2": {
                "name": "On time 2",
                "value_template": "{{ value_json.on_time_seconds_2 | default(0) | int }}",
                "unit": "s",
                "device_class": "duration",
                "state_class": "total_increasing",
            },

            # --- Misc / Diagnostics ---
            "fabrication_no": {
                "name": "Fabrication no",
                "value_template": "{{ value_json.fabrication_no | default(0) }}",
                "unit": None,
                "device_class": None,
                "state_class": None,
            },
            "manufacturer_spec": {
                "name": "Manufacturer spec",
                "value_template": "{{ value_json.manufacturer_spec | default(0) }}",
                "unit": None,
                "device_class": None,
                "state_class": None,
            },
            "manufacturer_spec_2": {
                "name": "Manufacturer spec 2",
                "value_template": "{{ value_json.manufacturer_spec_2 | default(0) }}",
                "unit": None,
                "device_class": None,
                "state_class": None,
            },
        }

        for key, cfg in sensors.items():
            unique_id = f"kamstrup_{key}"
            topic = f"{self.s.ha_discovery_prefix}/sensor/{unique_id}/config"

            payload = {
                "name": cfg["name"],
                "object_id": f"kamstrup_multical_{key}",
                "unique_id": unique_id,
                "state_topic": base_json_topic,
                "value_template": cfg["value_template"],
                "availability_topic": avail_topic,
                "payload_available": self.s.avail_online,
                "payload_not_available": self.s.avail_offline,
                "device": device,
            }

            if cfg.get("unit") is not None:
                payload["unit_of_measurement"] = cfg["unit"]
            if cfg.get("device_class") is not None:
                payload["device_class"] = cfg["device_class"]
            if cfg.get("state_class") is not None:
                payload["state_class"] = cfg["state_class"]

            self.client.publish(topic, json.dumps(payload, ensure_ascii=False), qos=1, retain=True)

    # ---------- Availability ----------
    def publish_online(self):
        self.client.publish(self.topic_availability(), self.s.avail_online, qos=1, retain=True)

    def publish_offline(self):
        self.client.publish(self.topic_availability(), self.s.avail_offline, qos=1, retain=True)

    # ---------- MQTT Connection ----------
    def connect(self) -> mqtt.Client:
        client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)

        if self.s.mqtt_user:
            client.username_pw_set(self.s.mqtt_user, self.s.mqtt_pass)

        bridge_avail = self.topic_bridge_availability()

        # LWT (bridge offline if hard crash)
        client.will_set(bridge_avail, self.s.avail_offline, qos=1, retain=True)

        # Reconnect backoff
        client.reconnect_delay_set(min_delay=1, max_delay=60)

        def on_connect(_client, _userdata, _flags, reason_code, _properties=None):
            write_log(f"MQTT connected, reason_code={reason_code}")

            # Bridge online
            _client.publish(bridge_avail, self.s.avail_online, qos=1, retain=True)

            # Re-publish discovery + online (important after broker restart)
            self.publish_ha_discovery()
            self.publish_online()

        def on_disconnect(_client, _userdata, disconnect_flags, reason_code, properties):
            write_log(f"MQTT disconnected, reason_code={reason_code} (will retry)")

        client.on_connect = on_connect
        client.on_disconnect = on_disconnect

        # Async connect so app can start even if broker down
        client.connect_async(self.s.mqtt_host, self.s.mqtt_port, keepalive=60)
        client.loop_start()

        self.client = client
        return client

    def disconnect(self):
        if not self.client:
            return
        try:
            self.client.loop_stop()
            self.client.disconnect()
        except Exception:
            pass

    # ---------- Publish sensor data ----------
    def publish(self, payload: dict):
        if not self.client or not self.client.is_connected():
            return

        data = dict(payload)

        self.client.publish(
            self.topic_json(),
            json.dumps(data, ensure_ascii=False),
            qos=self.s.mqtt_qos,
            retain=self.s.mqtt_retain,
        )
