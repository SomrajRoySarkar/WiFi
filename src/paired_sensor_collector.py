import asyncio
import csv
import subprocess
import re
from datetime import datetime
from pathlib import Path

from bleak import BleakScanner

PROJECT_DIR = Path.home() / "ResQSense"
OUTPUT_FILE = PROJECT_DIR / "data" / "raw" / "paired_sensor_data.csv"

INTERFACES = [
    "wlp45s0",
    "wlx00ada730f850",
]

SCAN_SECONDS = 15

LABELS = {
    "1": "empty_room",
    "2": "person_stationary",
    "3": "person_moving",
}


def scan_wifi():
    rssi_values = []

    for interface in INTERFACES:
        command = [
            "sudo", "-n", "iw",
            "dev", interface, "scan"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            continue

        for line in result.stdout.splitlines():
            match = re.search(
                r"signal: (-?\d+(?:\.\d+)?) dBm",
                line
            )

            if match:
                rssi_values.append(float(match.group(1)))

    return rssi_values


async def scan_bluetooth():
    scanner = BleakScanner()

    await scanner.start()
    await asyncio.sleep(SCAN_SECONDS)
    await scanner.stop()

    device_data = scanner.discovered_devices_and_advertisement_data

    rssi_values = [
        advertisement.rssi
        for _, advertisement in device_data.values()
        if advertisement.rssi is not None
    ]

    return rssi_values


async def collect_window(label):
    print(f"\nCollecting {SCAN_SECONDS}-second sensor window...")

    wifi_values = scan_wifi()
    bluetooth_values = await scan_bluetooth()

    timestamp = datetime.now().astimezone().isoformat()

    row = {
        "timestamp": timestamp,
        "condition": label,
        "wifi_observation_count": len(wifi_values),
        "wifi_average_rssi": (
            sum(wifi_values) / len(wifi_values)
            if wifi_values else ""
        ),
        "wifi_minimum_rssi": min(wifi_values) if wifi_values else "",
        "wifi_maximum_rssi": max(wifi_values) if wifi_values else "",
        "ble_device_count": len(bluetooth_values),
        "ble_average_rssi": (
            sum(bluetooth_values) / len(bluetooth_values)
            if bluetooth_values else ""
        ),
        "ble_minimum_rssi": min(bluetooth_values) if bluetooth_values else "",
        "ble_maximum_rssi": max(bluetooth_values) if bluetooth_values else "",
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    file_exists = OUTPUT_FILE.exists() and OUTPUT_FILE.stat().st_size > 0

    with OUTPUT_FILE.open("a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=row.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(row)

    print(f"Condition: {label}")
    print(f"Wi-Fi readings: {len(wifi_values)}")
    print(f"BLE devices: {len(bluetooth_values)}")
    print(f"Saved to: {OUTPUT_FILE}")


async def main():
    print("ResQSense Paired Wi-Fi + Bluetooth Collector")
    print("Choose condition:")
    print("1 - Empty room")
    print("2 - Person stationary")
    print("3 - Person moving")
    print("q - Quit")

    while True:
        choice = input("\nCondition: ").strip().lower()

        if choice == "q":
            break

        if choice not in LABELS:
            print("Invalid choice. Select 1, 2, 3 or q.")
            continue

        await collect_window(LABELS[choice])


if __name__ == "__main__":
    asyncio.run(main())