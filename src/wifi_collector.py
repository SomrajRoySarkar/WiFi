import subprocess
import re
import csv
import time
from datetime import datetime
from pathlib import Path

# ResQSense Wi-Fi RSSI Collector

PROJECT_DIR = Path.home() / "ResQSense"
OUTPUT_FILE = PROJECT_DIR / "data" / "raw" / "wifi" / "wifi_rssi.csv"

INTERFACES = [
    "wlp45s0",
    "wlx00ada730f850"
]


def scan_wifi(interface):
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
        return []

    observations = []
    current_bss = None

    for line in result.stdout.splitlines():

        bss_match = re.search(
            r"BSS ([0-9a-fA-F:]+)", line
        )

        if bss_match:
            if current_bss and "rssi_dbm" in current_bss:
                observations.append(current_bss)

            current_bss = {
                "bssid": bss_match.group(1),
                "interface": interface
            }

        elif current_bss:

            ssid_match = re.search(r"SSID: (.*)", line)
            signal_match = re.search(
                r"signal: (-?\d+(?:\.\d+)?) dBm", line
            )
            freq_match = re.search(r"freq: (\d+(?:\.\d+)?)", line)

            if ssid_match:
                current_bss["ssid"] = ssid_match.group(1)

            if signal_match:
                current_bss["rssi_dbm"] = float(signal_match.group(1))

            if freq_match:
                current_bss["frequency_mhz"] = float(freq_match.group(1))

    if current_bss and "rssi_dbm" in current_bss:
        observations.append(current_bss)

    return observations


def main():

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    print("ResQSense Wi-Fi RSSI Collector")
    print("Press CTRL+C to stop.\n")

    file_exists = OUTPUT_FILE.exists()

    with open(OUTPUT_FILE, "a", newline="") as csvfile:

        fieldnames = [
            "timestamp",
            "interface",
            "bssid",
            "ssid",
            "frequency_mhz",
            "rssi_dbm"
        ]

        writer = csv.DictWriter(
            csvfile,
            fieldnames=fieldnames
        )

        if not file_exists or OUTPUT_FILE.stat().st_size == 0:
            writer.writeheader()

        try:
            while True:

                for interface in INTERFACES:

                    observations = scan_wifi(interface)

                    for item in observations:

                        item["timestamp"] = datetime.now().astimezone().isoformat()

                        writer.writerow(item)

                        print(
                            f"{interface} | "
                            f"{item.get('ssid', '<hidden>')} | "
                            f"{item['rssi_dbm']} dBm"
                        )

                    csvfile.flush()

                print("-" * 45)
                time.sleep(5)

        except KeyboardInterrupt:
            print("\nCollection stopped.")
            print(f"Data saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
