# 🌬️ SmartPioneers IoT Wind Direction Sensor

<p align="center">
  <img src="dashboard/logo_iot.png" alt="SmartPioneers Logo" width="180">
</p>

<p align="center">
  An IoT environmental monitoring system built using Raspberry Pi Pico W, MicroPython, ThingSpeak, IR sensors, and a responsive web dashboard.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Board-Raspberry%20Pi%20Pico%20W-red">
  <img src="https://img.shields.io/badge/Language-MicroPython-blue">
  <img src="https://img.shields.io/badge/Cloud-ThingSpeak-orange">
  <img src="https://img.shields.io/badge/Dashboard-HTML%20%7C%20JavaScript-yellow">
  <img src="https://img.shields.io/badge/Status-Reconstructed-green">
</p>

---

## 📌 Quick Navigation

- [Project Overview](#-project-overview)
- [Main Features](#-main-features)
- [System Flow](#-system-flow)
- [Project Structure](#-project-structure)
- [Hardware Requirements](#-hardware-requirements)
- [Software Requirements](#-software-requirements)
- [ThingSpeak Configuration](#-thingspeak-configuration)
- [Run the Pico W Program](#-run-the-pico-w-program)
- [Open the Dashboard](#-open-the-dashboard)
- [Security Notes](#-security-notes)
- [Team Members](#-team-members)
- [Recovery Notice](#-recovery-notice)

---

## 🚀 Project Overview

SmartPioneers is an IoT environmental monitoring system that measures:

- wind direction;
- light intensity;
- Raspberry Pi Pico W internal temperature.

The Raspberry Pi Pico W collects sensor readings and uploads them to ThingSpeak through Wi-Fi.

The dashboard retrieves the sensor data from ThingSpeak and displays it using:

- a wind-direction compass;
- temperature and light readings;
- live historical charts;
- CSV export for the previous seven days.

---

## ✨ Main Features

| Feature | Description |
|---|---|
| 🧭 Wind Direction Detection | Detects eight compass directions using four IR sensors |
| 🔢 Degree Conversion | Converts compass directions into values from 0° to 315° |
| 📊 Dominant Wind Calculation | Selects the most frequently detected direction during each interval |
| 🌡️ Temperature Monitoring | Reads the Raspberry Pi Pico W internal temperature |
| ☀️ Light Monitoring | Converts LDR readings into a light-intensity percentage |
| ☁️ ThingSpeak Integration | Uploads readings to a ThingSpeak channel |
| 📥 Offline Queue | Temporarily stores packets when Wi-Fi is unavailable |
| 📈 Web Dashboard | Displays live readings and historical charts |
| 📄 CSV Export | Downloads the last seven days of sensor data |

---

## 🔄 System Flow

```text
IR Wind Sensors
      │
LDR Sensor
      │
Pico Internal Temperature
      │
      ▼
Raspberry Pi Pico W
      │
      ▼
Wi-Fi Connection
      │
      ▼
ThingSpeak Cloud
      │
      ▼
HTML Dashboard
```

### ThingSpeak field mapping

| ThingSpeak Field | Sensor Data |
|---|---|
| Field 1 | Temperature in °C |
| Field 2 | Light intensity in % |
| Field 3 | Wind direction in degrees |

---

## 🧰 Hardware Requirements

<details>
<summary><strong>Click to view the hardware list</strong></summary>

<br>

- Raspberry Pi Pico W
- Four IR obstacle avoidance sensors
- Light-dependent resistor
- 5V-to-3.3V level shifters
- Breadboard
- Jumper wires
- Metal shaft
- Ball bearing
- Wind vane
- Weatherproof junction box
- Power bank or USB power supply

</details>

---

## 💻 Software Requirements

<details>
<summary><strong>Click to view the software list</strong></summary>

<br>

- Thonny IDE
- MicroPython firmware for Raspberry Pi Pico W
- Modern web browser
- ThingSpeak account
- Git
- Visual Studio Code, optional

The dashboard also uses:

- Tailwind CSS
- Chart.js
- ThingSpeak REST API

</details>

---

## 📊 Dashboard Functions

The dashboard provides:

- current wind direction in degrees;
- compass direction;
- estimated analog output;
- temperature reading;
- light intensity reading;
- wind direction chart;
- temperature chart;
- light intensity chart;
- connection status;
- latest cloud timestamp;
- seven-day CSV export.

---

## 🖥️ Dashboard Screenshots

### Main Monitoring Dashboard

<img width="888" height="602" alt="Screenshot 2026-07-21 191417" src="https://github.com/user-attachments/assets/2a3de611-27e8-4d3f-9281-18942580177c" />


### Live Data Charts

<img width="887" height="498" alt="Screenshot 2026-07-21 191439" src="https://github.com/user-attachments/assets/599a9d24-ec55-4179-afa5-ffa19760f9c4" />

---

## 📚 Documentation

The complete project documentation is available here:

```text
documentation/SmartPioneers DIY IOT Wind Direction Sensor.pdf
```

---

<p align="center">
  Built with Raspberry Pi Pico W, MicroPython, ThingSpeak, and teamwork.
</p>
