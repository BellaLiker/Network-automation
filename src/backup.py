
from datetime import datetime
from pathlib import Path
from getpass import getpass

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException,
)

BACKUP_DIR = Path("backups")

ROUTER = {
    "device_type": "mikrotik_routeros",
    "host": "192.168.42.128",
    "port": 22,
    "timeout": 15,
}


def create_backup():
    print("=" * 50)
    print("MIKROTIK CONFIGURATION BACKUP")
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

        print("Connected successfully!")

        print("\nExporting configuration...")

        config = connection.send_command(
            "/export",
            read_timeout=60
        )

        if not config.strip():
            raise RuntimeError("Configuration export is empty.")

        BACKUP_DIR.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = f"backup_HO-RTR-01_{timestamp}.rsc"
        backup_path = BACKUP_DIR / filename

        backup_path.write_text(
            config + "\n",
            encoding="utf-8"
        )

        print("\nBackup completed successfully!")
        print(f"File: {backup_path}")
        print(f"Size: {backup_path.stat().st_size} bytes")

    except NetmikoAuthenticationException:
        print("ERROR: Authentication failed.")

    except NetmikoTimeoutException:
        print("ERROR: Connection timed out.")

    except Exception as error:
        print(f"ERROR: {error}")

    finally:
        if connection:
            connection.disconnect()
            print("\nSSH connection closed.")


if __name__ == "__main__":
    create_backup()
