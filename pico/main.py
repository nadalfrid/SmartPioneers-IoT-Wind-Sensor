from machine import Pin, ADC
import time
import network
import urequests
import gc

from config import (
    WIFI_SSID,
    WIFI_PASSWORD,
    THINGSPEAK_WRITE_API_KEY,
    THINGSPEAK_UPDATE_URL,
)

# ==========================================
# 1. CONFIGURATION
# ==========================================

CONFIG = {
    # Wi-Fi settings
    "SSID": WIFI_SSID,
    "PASS": WIFI_PASSWORD,
    "MAX_RETRIES": 10,
    "RETRY_DELAY": 5,

    # ThingSpeak settings
    "API_KEY": THINGSPEAK_WRITE_API_KEY,
    "URL": THINGSPEAK_UPDATE_URL,

    # Timing settings
    "INTERVAL_NORMAL": 30 * 60,
    "INTERVAL_INITIAL": 15,
    "SENSOR_READ_DELAY": 10,

    # Queue settings
    "MAX_QUEUE_SIZE": 48,

    # Pin definitions
    "PIN_LED": "LED",
    "PIN_LDR": 26,
    "PINS_WIND": [12, 13, 14, 15],
}

# ==========================================
# 2. SYSTEM UTILITIES
# ==========================================

led = Pin(CONFIG["PIN_LED"], Pin.OUT)
start_tick = time.ticks_ms()


def log(tag, message):
    """Print a formatted system log message."""
    seconds = time.ticks_diff(
        time.ticks_ms(),
        start_tick,
    ) / 1000

    print(
        f"[{seconds:>8.1f}s] "
        f"[{tag:<8}] "
        f"{message}"
    )


# ==========================================
# 3. WI-FI MANAGEMENT
# ==========================================

wlan = network.WLAN(network.STA_IF)
wlan.active(True)


def blink_success():
    """Blink the onboard LED three times."""
    for _ in range(3):
        led.off()
        time.sleep(0.1)

        led.on()
        time.sleep(0.1)

    led.value(1 if wlan.isconnected() else 0)


def connect_wifi():
    """
    Connect the Pico W to Wi-Fi.

    Returns:
        bool: True when connected, otherwise False.
    """

    if wlan.isconnected():
        return True

    log(
        "WIFI",
        f"Attempting connection to '{CONFIG['SSID']}'...",
    )

    try:
        wlan.connect(
            CONFIG["SSID"],
            CONFIG["PASS"],
        )
    except Exception as error:
        log(
            "WIFI",
            f"Could not start connection: {error}",
        )
        led.off()
        return False

    for attempt in range(
        1,
        CONFIG["MAX_RETRIES"] + 1,
    ):
        status = wlan.status()

        if wlan.isconnected():
            ip_address = wlan.ifconfig()[0]

            log(
                "WIFI",
                f"Connected. IP address: {ip_address}",
            )

            try:
                wlan.config(pm=0xA11140)
            except Exception as error:
                log(
                    "WIFI",
                    f"Could not disable power saving: {error}",
                )

            led.on()
            return True

        if status < 0:
            log(
                "WIFI",
                f"Connection error status: {status}",
            )
            break

        log(
            "WIFI",
            (
                f"Waiting for connection "
                f"({attempt}/{CONFIG['MAX_RETRIES']})"
            ),
        )

        led.toggle()
        time.sleep(CONFIG["RETRY_DELAY"])

    log(
        "WIFI",
        "Connection failed. Continuing in offline mode.",
    )

    led.off()
    return False


# ==========================================
# 4. DATA QUEUE AND UPLOAD
# ==========================================

data_queue = []


def upload_packet(packet):
    """
    Upload one packet to ThingSpeak.

    Returns:
        bool: True only when ThingSpeak accepts the update.
    """

    url = (
        f"{CONFIG['URL']}"
        f"?api_key={CONFIG['API_KEY']}"
        f"&field1={packet['temp']}"
        f"&field2={packet['light']}"
        f"&field3={packet['wind']}"
    )

    response = None

    try:
        response = urequests.get(url)

        status_code = response.status_code
        response_text = response.text.strip()

        return (
            status_code == 200
            and response_text != "0"
            and response_text != ""
        )

    except Exception as error:
        log(
            "UPLOAD",
            f"Request error: {error}",
        )
        return False

    finally:
        if response is not None:
            try:
                response.close()
            except Exception:
                pass

        gc.collect()


def add_packet_to_queue(packet):
    """Add a packet while preventing unlimited queue growth."""

    if len(data_queue) >= CONFIG["MAX_QUEUE_SIZE"]:
        data_queue.pop(0)

        log(
            "QUEUE",
            "Queue full. Oldest packet removed.",
        )

    data_queue.append(packet)

    log(
        "QUEUE",
        f"Packet stored. Queue size: {len(data_queue)}",
    )


def process_queue():
    """Upload queued packets in first-in, first-out order."""

    if not wlan.isconnected():
        log(
            "QUEUE",
            "Wi-Fi unavailable. Attempting reconnection.",
        )

        if not connect_wifi():
            log(
                "QUEUE",
                "Upload postponed because Wi-Fi is unavailable.",
            )
            return

    if not data_queue:
        log(
            "QUEUE",
            "Queue empty.",
        )
        return

    log(
        "QUEUE",
        f"Processing {len(data_queue)} queued packet(s).",
    )

    while data_queue:
        packet = data_queue[0]

        log(
            "UPLOAD",
            (
                f"Sending T={packet['temp']}, "
                f"L={packet['light']}, "
                f"W={packet['wind']}"
            ),
        )

        if upload_packet(packet):
            log(
                "UPLOAD",
                "ThingSpeak accepted the packet.",
            )

            data_queue.pop(0)
            blink_success()
            gc.collect()

        else:
            log(
                "UPLOAD",
                "Upload failed. Packet retained.",
            )
            break


# ==========================================
# 5. SENSOR SETUP
# ==========================================

class WindVane:
    """Read four digital wind-direction sensors."""

    def __init__(self, pins):
        self.pins = [
            Pin(
                pin_number,
                Pin.IN,
                Pin.PULL_DOWN,
            )
            for pin_number in pins
        ]

    def get_data(self):
        """Return the detected compass direction."""

        values = [
            pin.value()
            for pin in self.pins
        ]

        north, east, south, west = values

        if north and east:
            return "North-East"

        if south and east:
            return "South-East"

        if south and west:
            return "South-West"

        if north and west:
            return "North-West"

        if north:
            return "North"

        if east:
            return "East"

        if south:
            return "South"

        if west:
            return "West"

        return "No_Wind"


wind_sensor = WindVane(
    CONFIG["PINS_WIND"]
)

temp_sensor = ADC(
    ADC.CORE_TEMP
)

ldr_sensor = ADC(
    CONFIG["PIN_LDR"]
)

wind_map = {
    "North": 0,
    "North-East": 45,
    "East": 90,
    "South-East": 135,
    "South": 180,
    "South-West": 225,
    "West": 270,
    "North-West": 315,
    "No_Wind": 0,
}


def read_temperature():
    """Read the Pico's internal temperature in Celsius."""

    voltage = (
        temp_sensor.read_u16()
        * (3.3 / 65535)
    )

    temperature = (
        27
        - (voltage - 0.706) / 0.001721
    )

    return temperature


def read_light_percentage():
    """Read the LDR and convert it to a percentage."""

    raw_value = ldr_sensor.read_u16()

    percentage = (
        100
        - ((raw_value / 65535) * 100)
    )

    percentage = max(
        0,
        min(percentage, 100),
    )

    return round(
        percentage,
        1,
    )


# ==========================================
# 6. MAIN SYSTEM LOOP
# ==========================================

temperature_readings = []
light_readings = []
wind_readings = []

interval_start = time.ticks_ms()
current_interval = CONFIG["INTERVAL_INITIAL"]
first_run = True

log(
    "SYSTEM",
    "System initializing.",
)

log(
    "SYSTEM",
    f"First upload scheduled in {current_interval} seconds.",
)

time.sleep(1)
connect_wifi()

while True:
    try:
        # Read sensors
        wind_direction = wind_sensor.get_data()
        temperature = read_temperature()
        light_percentage = read_light_percentage()

        # Store readings
        temperature_readings.append(
            temperature
        )

        light_readings.append(
            light_percentage
        )

        if wind_direction != "No_Wind":
            wind_readings.append(
                wind_direction
            )

        # Prevent sensor buffers from growing excessively
        if len(temperature_readings) > 1500:
            temperature_readings = (
                temperature_readings[-100:]
            )

            light_readings = (
                light_readings[-100:]
            )

            wind_readings = (
                wind_readings[-100:]
            )

            gc.collect()

        # Display current state
        if wlan.isconnected():
            led.on()
            wifi_status = "[ONLINE]"
        else:
            led.off()
            wifi_status = "[OFFLINE]"

        free_memory = gc.mem_free()

        print(
            f"{wifi_status} "
            f"Wind: {wind_direction:<10} | "
            f"Temp: {temperature:>4.1f}°C | "
            f"Light: {light_percentage:>5.1f}% | "
            f"RAM: {free_memory} | "
            f"Queue: {len(data_queue)}"
        )

        if free_memory < 30000:
            gc.collect()

        elapsed_ms = time.ticks_diff(
            time.ticks_ms(),
            interval_start,
        )

        elapsed_seconds = elapsed_ms / 1000

        if elapsed_seconds >= current_interval:
            print("-" * 60)

            log(
                "SYSTEM",
                "Upload interval reached.",
            )

            if temperature_readings:
                average_temperature = round(
                    sum(temperature_readings)
                    / len(temperature_readings),
                    2,
                )

                average_light = round(
                    sum(light_readings)
                    / len(light_readings),
                    2,
                )

                dominant_wind = "No_Wind"

                if wind_readings:
                    dominant_wind = max(
                        set(wind_readings),
                        key=wind_readings.count,
                    )

                wind_degrees = wind_map.get(
                    dominant_wind,
                    0,
                )

                log(
                    "DATA",
                    (
                        f"Average temperature: "
                        f"{average_temperature}°C | "
                        f"Average light: "
                        f"{average_light}% | "
                        f"Wind: {dominant_wind}"
                    ),
                )

                packet = {
                    "temp": average_temperature,
                    "light": average_light,
                    "wind": wind_degrees,
                }

                add_packet_to_queue(packet)

                temperature_readings = []
                light_readings = []
                wind_readings = []

            process_queue()

            interval_start = time.ticks_ms()

            if first_run:
                first_run = False

                current_interval = (
                    CONFIG["INTERVAL_NORMAL"]
                )

                log(
                    "SYSTEM",
                    "Initial phase completed. Using 30-minute intervals.",
                )

            print("-" * 60)

        time.sleep(
            CONFIG["SENSOR_READ_DELAY"]
        )

    except KeyboardInterrupt:
        log(
            "SYSTEM",
            "Program stopped manually.",
        )

        led.off()
        break

    except Exception as error:
        log(
            "CRITICAL",
            f"Main-loop error: {error}",
        )

        gc.collect()
        time.sleep(5)