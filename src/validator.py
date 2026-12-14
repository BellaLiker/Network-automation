
import ipaddress

from src.inventory import load_inventory


ALLOWED_DEVICE_TYPES = {
    "router",
    "switch",
    "access_point",
    "firewall",
}

REQUIRED_FIELDS = [
    "hostname",
    "site",
    "device_type",
    "vendor",
    "platform",
    "management_ip",
    "ssh_port",
    "environment",
    "enabled",
]


def validate_inventory(devices):
    errors = []
    seen_hostnames = set()
    seen_ips = set()

    for index, device in enumerate(devices, start=2):
        hostname = str(device.get("hostname", "")).strip()
        management_ip = str(device.get("management_ip", "")).strip()

        # 1. Required fields
        for field in REQUIRED_FIELDS:
            if not str(device.get(field, "")).strip():
                errors.append(
                    f"Row {index}: Missing required field '{field}'"
                )

        # 2. Duplicate hostname
        hostname_key = hostname.lower()

        if hostname:
            if hostname_key in seen_hostnames:
                errors.append(
                    f"Row {index}: Duplicate hostname '{hostname}'"
                )
            else:
                seen_hostnames.add(hostname_key)

        # 3. Duplicate management IP
        if management_ip:
            if management_ip in seen_ips:
                errors.append(
                    f"Row {index}: Duplicate IP '{management_ip}'"
                )
            else:
                seen_ips.add(management_ip)

        # 4. IP address validation
        try:
            ipaddress.ip_address(management_ip)
        except ValueError:
            errors.append(
                f"Row {index}: Invalid IP address '{management_ip}'"
            )

        # 5. Device type validation
        device_type = str(device.get("device_type", "")).strip().lower()

        if device_type and device_type not in ALLOWED_DEVICE_TYPES:
            errors.append(
                f"Row {index}: Invalid device type '{device_type}'"
            )

        # 6. SSH port validation
        try:
            port = int(device.get("ssh_port"))
            if not 1 <= port <= 65535:
                errors.append(
                    f"Row {index}: Invalid SSH port '{port}'"
                )
        except (ValueError, TypeError):
            errors.append(
                f"Row {index}: SSH port must be an integer"
            )

        # 7. Enabled validation
        enabled = device.get("enabled")

        if not isinstance(enabled, bool):
            errors.append(
                f"Row {index}: Enabled must be True or False"
            )

    return errors


if __name__ == "__main__":
    devices = load_inventory()

    print("=" * 50)
    print("NETWORK INVENTORY VALIDATION")
    print("=" * 50)

    errors = validate_inventory(devices)

    if errors:
        print(f"\nVALIDATION FAILED: {len(errors)} error(s)\n")

        for error in errors:
            print("[ERROR]", error)
    else:
        print(f"\nVALIDATION PASSED: {len(devices)} device(s)")
        print("All inventory records are valid.")

    print("=" * 50)
