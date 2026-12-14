
import json
from datetime import datetime
from pathlib import Path
from getpass import getpass

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException,
)

from src.inventory import load_inventory


REPORT_DIR = Path("reports")
REPORT_FILE = REPORT_DIR / "multi_device_report.json"

SUPPORTED_DEVICES = {
    ("mikrotik", "routeros"): "mikrotik_routeros",
}


def collect_device_data(device, username, password):
    vendor = device["vendor"].lower()
    platform = device["platform"].lower()

    device_type = SUPPORTED_DEVICES.get((vendor, platform))

    if not device_type:
        return {
            "status": "SKIPPED",
            "reason": "Unsupported device platform"
        }

    connection = None

    try:
        connection_parameters = {
            "device_type": device_type,
            "host": device["management_ip"],
            "username": username,
            "password": password,
            "port": device["ssh_port"],
            "timeout": 15,
        }

        print(f"\nConnecting to {device['hostname']}...")

        connection = ConnectHandler(**connection_parameters)

        print(f"Connected: {device['hostname']}")

        data = {
            "identity": connection.send_command(
                "/system identity print"
            ),
            "resources": connection.send_command(
                "/system resource print"
            ),
            "interfaces": connection.send_command(
                "/interface print"
            ),
        }

        return {
            "status": "SUCCESS",
            "hostname": device["hostname"],
            "management_ip": device["management_ip"],
            "data": data,
        }

    except NetmikoAuthenticationException:
        print(f"Authentication failed: {device['hostname']}")
        return {"status": "FAILED", "reason": "Authentication failed"}

    except NetmikoTimeoutException:
        print(f"Connection timeout: {device['hostname']}")
        return {"status": "FAILED", "reason": "Connection timeout"}

    except Exception as error:
        print(f"Error on {device['hostname']}: {error}")
        return {"status": "FAILED", "reason": str(error)}

    finally:
        if connection:
            connection.disconnect()
            print(f"Disconnected: {device['hostname']}")


def main():
    print("=" * 55)
    print("MULTI-DEVICE NETWORK AUTOMATION")
    print("=" * 55)

    devices = load_inventory()

    enabled_devices = [
        device for device in devices
        if device["enabled"] is True
    ]

    if not enabled_devices:
        print("No enabled devices found.")
        return

    print(f"\nEnabled devices: {len(enabled_devices)}")

    username = input("MikroTik username: ")
    password = getpass("MikroTik password: ")

    results = []

    for device in enabled_devices:
        result = collect_device_data(
            device,
            username,
            password
        )

        results.append({
            "inventory_hostname": device["hostname"],
            **result,
        })

    report = {
        "collected_at": datetime.now().astimezone().isoformat(),
        "total_devices": len(enabled_devices),
        "successful": sum(
            item["status"] == "SUCCESS" for item in results
        ),
        "failed": sum(
            item["status"] == "FAILED" for item in results
        ),
        "skipped": sum(
            item["status"] == "SKIPPED" for item in results
        ),
        "results": results,
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    REPORT_FILE.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)
    print("MULTI-DEVICE AUTOMATION SUMMARY")
    print("=" * 55)
    print(f"Total:     {report['total_devices']}")
    print(f"Successful: {report['successful']}")
    print(f"Failed:     {report['failed']}")
    print(f"Skipped:    {report['skipped']}")
    print(f"\nReport saved: {REPORT_FILE}")


if __name__ == "__main__":
    main()
