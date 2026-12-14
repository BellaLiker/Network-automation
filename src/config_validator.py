
import ipaddress

from src.config_manager import (
    load_company_policy,
    load_devices,
)

SUPPORTED_VENDORS = {
    "mikrotik",
    "cisco",
    "unifi",
    "ruijie",
}

SUPPORTED_PLATFORMS = {
    "routeros",
    "ios",
    "controller",
    "reos",
}


def validate_policy(policy):
    errors = []

    company = policy.get("company")
    network = policy.get("network")
    security = policy.get("security")
    automation = policy.get("automation")

    if not isinstance(company, dict):
        errors.append("Company configuration must be a dictionary.")
        company = {}

    if not isinstance(network, dict):
        errors.append("Network configuration must be a dictionary.")
        network = {}

    if not isinstance(security, dict):
        errors.append("Security configuration must be a dictionary.")
        security = {}

    if not isinstance(automation, dict):
        errors.append("Automation configuration must be a dictionary.")
        automation = {}

    if not company.get("name"):
        errors.append("Company name is missing.")

    required_vlans = [
        "management_vlan",
        "staff_vlan",
        "guest_vlan",
    ]

    seen_vlans = set()

    for field in required_vlans:
        vlan_id = network.get(field)

        if not isinstance(vlan_id, int) or isinstance(vlan_id, bool):
            errors.append(f"{field} must be an integer.")
            continue

        if not 1 <= vlan_id <= 4094:
            errors.append(f"{field} has invalid VLAN ID: {vlan_id}")
        elif vlan_id in seen_vlans:
            errors.append(f"Duplicate VLAN ID: {vlan_id}")
        else:
            seen_vlans.add(vlan_id)

    for field in [
        "ssh_enabled",
        "telnet_enabled",
        "require_backup_before_change",
        "require_approval",
    ]:
        if not isinstance(security.get(field), bool):
            errors.append(f"Security setting '{field}' must be True or False.")

    for field in [
        "dry_run_by_default",
        "allow_production_changes",
    ]:
        if not isinstance(automation.get(field), bool):
            errors.append(f"Automation setting '{field}' must be True or False.")

    if security.get("telnet_enabled") is True:
        errors.append("Security policy violation: Telnet must be disabled.")

    if automation.get("dry_run_by_default") is not True:
        errors.append("Automation must use dry-run by default.")

    return errors


def validate_devices(devices):
    errors = []
    seen_hostnames = set()
    seen_ips = set()

    for index, device in enumerate(devices, start=1):
        hostname = str(device.get("hostname", "")).strip()
        vendor = str(device.get("vendor", "")).strip().lower()
        platform = str(device.get("platform", "")).strip().lower()
        management_ip = str(device.get("management_ip", "")).strip()
        environment = str(device.get("environment", "")).strip().upper()

        if not hostname:
            errors.append(f"Device {index}: Hostname is missing.")
        elif hostname.lower() in seen_hostnames:
            errors.append(f"Device {index}: Duplicate hostname '{hostname}'.")
        else:
            seen_hostnames.add(hostname.lower())

        if vendor not in SUPPORTED_VENDORS:
            errors.append(f"Device {index}: Unsupported vendor '{vendor}'.")

        if platform not in SUPPORTED_PLATFORMS:
            errors.append(f"Device {index}: Unsupported platform '{platform}'.")

        try:
            ipaddress.ip_address(management_ip)
        except ValueError:
            errors.append(f"Device {index}: Invalid IP '{management_ip}'.")

        if management_ip:
            if management_ip in seen_ips:
                errors.append(f"Device {index}: Duplicate IP '{management_ip}'.")
            else:
                seen_ips.add(management_ip)

        if environment not in {"LAB", "STAGING", "PRODUCTION"}:
            errors.append(f"Device {index}: Invalid environment '{environment}'.")

        if not isinstance(device.get("enabled"), bool):
            errors.append(f"Device {index}: Enabled must be True or False.")

    return errors


def main():
    print("=" * 55)
    print("NETWORK CONFIGURATION VALIDATOR")
    print("=" * 55)

    try:
        policy = load_company_policy()
        devices = load_devices()

        policy_errors = validate_policy(policy)
        device_errors = validate_devices(devices)

        all_errors = policy_errors + device_errors

        if all_errors:
            print(f"\nVALIDATION FAILED: {len(all_errors)} error(s)")
            for error in all_errors:
                print("[ERROR]", error)
        else:
            print("\nVALIDATION PASSED")
            print(f"Policy: Valid")
            print(f"Devices: {len(devices)}")
            print("All configuration records are valid.")

    except Exception as error:
        print(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
