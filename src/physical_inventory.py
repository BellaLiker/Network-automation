
import csv
from pathlib import Path

INVENTORY_FILE = Path("inventory/physical_devices.csv")

def load_devices():
    with INVENTORY_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))

def main():
    devices = load_devices()

    print("=" * 65)
    print("PHYSICAL NETWORK DEVICE INVENTORY")
    print("=" * 65)

    for device in devices:
        print(f"\nHostname: {device['hostname']}")
        print(f"Type:     {device['device_type']}")
        print(f"Vendor:   {device['vendor']}")
        print(f"Model:    {device['model']}")

        if device["management_ip"]:
            print(f"IP:       {device['management_ip']}")
            print("Status:   READY FOR DISCOVERY")
        else:
            print("IP:       NOT DISCOVERED")
            print("Status:   PENDING")

    print("\nTotal devices:", len(devices))

if __name__ == "__main__":
    main()
