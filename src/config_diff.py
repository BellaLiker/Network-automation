
from pathlib import Path
import yaml

CURRENT_FILE = Path("config/current_vlans.yaml")
DESIRED_FILE = Path("config/desired_vlans.yaml")


def load_vlans(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError(f"Invalid YAML structure: {file_path}")

    vlans = config.get("vlans")

    if not isinstance(vlans, list):
        raise ValueError("The 'vlans' field must be a list.")

    result = {}

    for vlan in vlans:
        vlan_id = vlan.get("vlan_id")
        name = vlan.get("name")

        if not isinstance(vlan_id, int) or isinstance(vlan_id, bool):
            raise ValueError(f"Invalid VLAN ID: {vlan_id}")

        if not 1 <= vlan_id <= 4094:
            raise ValueError(f"VLAN ID out of range: {vlan_id}")

        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Invalid VLAN name for VLAN {vlan_id}")

        if vlan_id in result:
            raise ValueError(f"Duplicate VLAN ID: {vlan_id}")

        result[vlan_id] = name.strip()

    return result


def compare_vlans(current, desired):
    changes = []

    all_vlan_ids = sorted(set(current) | set(desired))

    for vlan_id in all_vlan_ids:
        old_name = current.get(vlan_id)
        new_name = desired.get(vlan_id)

        if old_name is None:
            changes.append({
                "action": "ADD",
                "vlan_id": vlan_id,
                "old_name": None,
                "new_name": new_name,
            })

        elif new_name is None:
            changes.append({
                "action": "REMOVE",
                "vlan_id": vlan_id,
                "old_name": old_name,
                "new_name": None,
            })

        elif old_name != new_name:
            changes.append({
                "action": "MODIFY",
                "vlan_id": vlan_id,
                "old_name": old_name,
                "new_name": new_name,
            })

        else:
            changes.append({
                "action": "NO_CHANGE",
                "vlan_id": vlan_id,
                "old_name": old_name,
                "new_name": new_name,
            })

    return changes


def display_diff(changes):
    print("\nNETWORK CONFIGURATION DIFF")
    print("=" * 65)

    for change in changes:
        action = change["action"]
        vlan_id = change["vlan_id"]

        if action == "ADD":
            print(f"[ADD] VLAN {vlan_id}: {change['new_name']}")

        elif action == "REMOVE":
            print(f"[REMOVE] VLAN {vlan_id}: {change['old_name']}")

        elif action == "MODIFY":
            print(
                f"[MODIFY] VLAN {vlan_id}: "
                f"{change['old_name']} -> {change['new_name']}"
            )

        else:
            print(f"[NO CHANGE] VLAN {vlan_id}: {change['old_name']}")

    changed = sum(
        item["action"] != "NO_CHANGE" for item in changes
    )

    print("\nSUMMARY")
    print("-" * 65)
    print(f"Total VLANs compared: {len(changes)}")
    print(f"Changes detected: {changed}")


def main():
    print("=" * 65)
    print("NETWORK AUTOMATION - CONFIGURATION DIFF ENGINE")
    print("=" * 65)

    try:
        current = load_vlans(CURRENT_FILE)
        desired = load_vlans(DESIRED_FILE)

        changes = compare_vlans(current, desired)
        display_diff(changes)

    except Exception as error:
        print(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
