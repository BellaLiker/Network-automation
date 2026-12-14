
import json
from pathlib import Path
from datetime import datetime
from getpass import getpass

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException,
)

REPORT_DIR = Path("reports")
REPORT_FILE = REPORT_DIR / "router_report.json"

ROUTER = {
    "device_type": "mikrotik_routeros",
    "host": "192.168.42.128",
    "port": 22,
    "timeout": 15,
}


def collect_router_data(connection):
    commands = {
        "identity": "/system identity print",
        "resources": "/system resource print",
        "interfaces": "/interface print",
        "ip_addresses": "/ip address print",
    }

    data = {}

    for name, command in commands.items():
        print(f"Collecting {name}...")
        data[name] = connection.send_command(command)

    return data


def save_report(data):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "hostname": "MikroTik-CHR-01",
        "management_ip": ROUTER["host"],
        "collected_at": datetime.now().astimezone().isoformat(),
        "status": "SUCCESS",
        "data": data,
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"\nReport saved: {REPORT_FILE}")


def main():
    print("=" * 50)
    print("NETWORK MONITORING ENGINE")
    print("=" * 50)

    username = input("Username: ")
    password = getpass("Password: ")

    device = {
        **ROUTER,
        "username": username,
        "password": password,
    }

    connection = None

    try:
        print("\nConnecting to MikroTik...")

        connection = ConnectHandler(**device)

        print("Connected successfully!\n")

        router_data = collect_router_data(connection)

        save_report(router_data)

        print("\nMonitoring completed successfully!")

    except NetmikoAuthenticationException:
        print("ERROR: Authentication failed.")

    except NetmikoTimeoutException:
        print("ERROR: Connection timed out.")

    except Exception as error:
        print(f"ERROR: {error}")

    finally:
        if connection:
            connection.disconnect()
            print("SSH connection closed.")


if __name__ == "__main__":
    main()
