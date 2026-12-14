
import csv
from pathlib import Path


INVENTORY_FILE = Path("inventory/devices.csv")


def load_inventory():
    devices = []

    with INVENTORY_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            # Convert SSH port safely
            raw_port = (row.get("ssh_port") or "").strip()

            try:
                row["ssh_port"] = int(raw_port)
            except ValueError:
                row["ssh_port"] = raw_port

            # Convert enabled safely
            raw_enabled = (
                row.get("enabled") or ""
            ).strip().lower()

            if raw_enabled == "true":
                row["enabled"] = True
            elif raw_enabled == "false":
                row["enabled"] = False
            else:
                row["enabled"] = raw_enabled

            devices.append(row)

    return devices


if __name__ == "__main__":

    inventory = load_inventory()

    print(f"Loaded {len(inventory)} devices\n")

    for device in inventory:
        print(
            f"{device['hostname']} | "
            f"{device['vendor']} | "
            f"{device['management_ip']} | "
            f"Enabled: {device['enabled']}"
        )
