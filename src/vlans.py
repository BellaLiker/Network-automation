
import yaml
from pathlib import Path

VLAN_FILE = Path("config/vlans.yaml")

def load_vlans():
    with VLAN_FILE.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    return config.get("vlans", [])


def validate_vlans(vlans):
    errors = []
    seen_ids = set()
    seen_names = set()

    for index, vlan in enumerate(vlans, start=1):
        vlan_id = vlan.get("vlan_id")
        name = str(vlan.get("name", "")).strip()

        # Validate VLAN ID
        if not isinstance(vlan_id, int) or isinstance(vlan_id, bool):
            errors.append(
                f"VLAN row {index}: VLAN ID must be an integer"
            )
            continue

        if not 1 <= vlan_id <= 4094:
            errors.append(
                f"VLAN row {index}: Invalid VLAN ID {vlan_id}"
            )

        # Check duplicate VLAN ID
        if vlan_id in seen_ids:
            errors.append(
                f"VLAN row {index}: Duplicate VLAN ID {vlan_id}"
            )
        else:
            seen_ids.add(vlan_id)

        # Validate VLAN name
        if not name:
            errors.append(
                f"VLAN row {index}: Missing VLAN name"
            )
        elif name.lower() in seen_names:
            errors.append(
                f"VLAN row {index}: Duplicate VLAN name {name}"
            )
        else:
            seen_names.add(name.lower())

    return errors


def main():
    print("=" * 50)
    print("VLAN CONFIGURATION VALIDATOR")
    print("=" * 50)

    vlans = load_vlans()
    errors = validate_vlans(vlans)

    if errors:
        print(f"\nVALIDATION FAILED: {len(errors)} error(s)")
        for error in errors:
            print("[ERROR]", error)
    else:
        print(f"\nVALIDATION PASSED: {len(vlans)} VLAN(s)")
        for vlan in vlans:
            print(
                f"VLAN {vlan['vlan_id']} | {vlan['name']}"
            )

    print("=" * 50)


if __name__ == "__main__":
    main()
