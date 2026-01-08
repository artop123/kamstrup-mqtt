# Kamstrup Multical Modbus → MQTT (Home Assistant)

This application reads data from a Kamstrup Multical energy meter using Modbus and publishes sensor readings to MQTT. It also publishes Home Assistant MQTT Discovery configs automatically, so sensors appear in Home Assistant without manual configuration.

<p align="left">
<img src="https://github.com/artop123/kamstrup-mqtt/actions/workflows/ci.yml/badge.svg" alt="CI tests">
<img src="https://github.com/artop123/kamstrup-mqtt/actions/workflows/publish.yml/badge.svg" alt="Docker publish">
</p>

![Kamstrup Multical](assets/kamstrup.jpg)

## Requirements

- Modbus wiring to the Kamstrup device. You may need assistance from your heating company
- USB M-Bus adapter, for example [this one from eBay](https://www.ebay.com/itm/396132088601)
- Docker + Docker Compose
- Mosquitto / MQTT broker (Home Assistant add-on or standalone)

## Docker Compose

Create `docker-compose.yml`:
- Use `ls /dev/ttyUSB*` on the host to find the correct device path
- The `MBUS_ADDRESS` is the last two or three digits of your Kamstrup serial number
- See the <a href="#environment-variables">environment variables</a> section for configuration options.

```yaml
services:
  kamstrup_mqtt:
    image: artop/kamstrup-mqtt:latest
    restart: unless-stopped
    devices:
      - "/dev/ttyUSB1:/dev/ttyUSB0" # map the USB device to USB0
    environment:
      MQTT_HOST: "192.168.68.1"
      MQTT_PORT: "1883"
      MQTT_USER: "mqttuser"
      MQTT_PASS: "mqttpass"
      MBUS_ADDRESS: 0
```

Start the container

```bash
docker compose up -d
```

The entities will be added to Home Assistant automatically if [MQTT Discovery](https://www.home-assistant.io/integrations/mqtt/#mqtt-discovery) is enabled.

See [statistics.md](statistics.md) if you need to migrate statistics from an old sensor.

## Build Locally

You can build the Docker image locally with the following commands:

```bash
git clone https://github.com/artop123/kamstrup-mqtt.git
cd kamstrup-mqtt

docker compose build
docker compose up -d
```

## Environment Variables

**Note**
Most Kamstrup M-Bus meters use **9600 baud, 8E1** (8 data bits, even parity, 1 stop bit).
If communication fails, verify the M-Bus address and serial parameters.

| Setting | Description | Default value
|--------|---------|----------|
| `MBUS_ADDRESS` | M-Bus primary address of the Kamstrup meter. | `1` |
| `MBUS_BAUDRATE` | Serial baud rate for M-Bus communication. | `9600` |
| `MBUS_BYTESIZE` | Number of data bits. Usually `8` for M-Bus. | `8` |
| `MBUS_PARITY` | Serial parity (`E` = even, `N` = none, `O` = odd). | `E` |
| `MBUS_STOPBITS` | Number of stop bits. | `1` |
| `MBUS_TIMEOUT` | Serial read timeout in seconds. | `0.5` |
| `PUBLISH_INTERVAL` | Publish interval (seconds). Sets how often sensor updates are sent to MQTT. | `60` |
| `MQTT_HOST` | MQTT broker hostname or IP address. | `localhost` |
| `MQTT_PORT` | MQTT broker port. | `1883` |
| `MQTT_USER` | MQTT username (if broker requires authentication). |  |
| `MQTT_PASS` | MQTT password (if broker requires authentication). |  |
| `MQTT_PREFIX` | Base MQTT topic prefix for all published topics. | `ruuvi` |
| `MQTT_RETAIN` | If `true`, published sensor JSON values are retained by the broker (latest value stored). | `false` |
| `MQTT_QOS` | MQTT QoS level for sensor JSON publishing (`0`, `1`, or `2`). | `0` |
| `HA_DISCOVERY_PREFIX` | Home Assistant MQTT discovery prefix. Home Assistant listens on this prefix for auto-discovery configs. | `homeassistant` |
| `AVAIL_ONLINE` | Payload sent to availability topics when the publisher/tag is online. | `online` |
| `AVAIL_OFFLINE` | Payload sent to availability topics when the publisher/tag is offline. | `offline` |
| `TZ` | Timezone for log messages (eg. `Europe/Helsinki`) | `Etc/UTC` |