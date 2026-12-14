
from pathlib import Path

from src.vlans import load_vlans, validate_vlans
from src.vlan_generator import generate_vlan_commands

OUTPUT_FILE = Path("config/generated_vlans.rsc")


def export_vlan_config(vlans):
    errors = validate_vlans(vlans)

    if errors:
        print("VALIDATION FAILED. Export cancelled.")
        for error in errors:
            print("[ERROR]", error)
        return False

    commands = generate_vlan_commands(vlans)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    content = [
        "# Generated MikroTik VLAN Configuration",
        "# Review before applying to any router",
        "",
        "/interface vlan",
    ]

    for vlan in vlans:
        vlan_id = vlan["vlan_id"]
        name = vlan["name"]

        content.append(
            f"add name=VLAN{vlan_id}-{name} "
            f"vlan-id={vlan_id} interface=ether1"
        )

    OUTPUT_FILE.write_text(
        "\n".join(content) + "\n",
        encoding="utf-8"
    )

    print("VLAN configuration exported successfully!")
    print(f"File: {OUTPUT_FILE}")
    print(f"VLAN count: {len(vlans)}")

    return True


def main():
    print("=" * 50)
    print("MIKROTIK VLAN CONFIGURATION EXPORTER")
    print("=" * 50)

    vlans = load_vlans()
    export_vlan_config(vlans)


if __name__ == "__main__":
    main()
