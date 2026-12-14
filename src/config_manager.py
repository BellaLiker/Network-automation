
from pathlib import Path
import yaml

POLICY_FILE = Path("config/network_policy.yaml")
DEVICES_FILE = Path("config/devices.yaml")


def load_yaml_file(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Invalid YAML structure: {file_path}")

    return data


def load_company_policy():
    return load_yaml_file(POLICY_FILE)


def load_devices():
    config = load_yaml_file(DEVICES_FILE)
    devices = config.get("devices")

    if not isinstance(devices, list):
        raise ValueError("The 'devices' field must be a list.")

    return devices


def display_company_policy(policy):
    company = policy.get("company", {})
    network = policy.get("network", {})
    security = policy.get("security", {})
    automation = policy.get("automation", {})

    print("\nCOMPANY NETWORK POLICY")
    print("=" * 50)

    print(f"Company: {company.get('name')}")
    print(f"Environment: {company.get('environment')}")

    print("\nVLAN POLICY")
    for name, vlan_id in network.items():
        print(f"{name}: VLAN {vlan_id}")

    print("\nSECURITY POLICY")
    for name, value in security.items():
        print(f"{name}: {value}")

    print("\nAUTOMATION POLICY")
    for name, value in automation.items():
        print(f"{name}: {value}")


def display_devices(devices):
    print("\nREGISTERED NETWORK DEVICES")
    print("=" * 70)

    for device in devices:
        status = "ENABLED" if device.get("enabled") is True else "DISABLED"

        print(
            f"{device.get('hostname')} | "
            f"{device.get('vendor')} | "
            f"{device.get('management_ip')} | "
            f"{status}"
        )

    enabled_count = sum(
        device.get("enabled") is True for device in devices
    )

    print(f"\nTotal devices: {len(devices)}")
    print(f"Enabled devices: {enabled_count}")


def main():
    print("=" * 50)
    print("NETWORK CONFIGURATION MANAGER")
    print("=" * 50)

    try:
        policy = load_company_policy()
        devices = load_devices()

        display_company_policy(policy)
        display_devices(devices)

        print("\nConfiguration loaded successfully!")

    except Exception as error:
        print(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
