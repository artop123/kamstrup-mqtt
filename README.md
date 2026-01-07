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

```yaml
services:
  restapi:
    image: artop/kamstrup-mqtt:latest
    restart: unless-stopped
    devices:
      - "/dev/ttyUSB1:/dev/ttyUSB0" # map the USB device to USB0
    environment:
      MBUS_ADDRESS: 0
      MBUS_BAUD: 9600
      MBUS_PARITY: "E"
      MBUS_BYTES: 8
      MBUS_STOP: 1
      MBUS_TIMEOUT: 1.0
      MQTT_HOST: "192.168.68.1"
      MQTT_PORT: "1883"
      MQTT_USER: "mqttuser"
      MQTT_PASS: "mqttpass"
```

Start the container

```bash
docker compose up -d
```

## Build Locally

You can build the Docker image locally with the following commands:

```bash
git clone https://github.com/artop123/kamstrup-mqtt.git
cd kamstrup-mqtt

docker compose build
docker compose up -d
```
