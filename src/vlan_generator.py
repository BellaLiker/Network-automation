
from src.vlans import load_vlans, validate_vlans


def generate_vlan_commands(vlans):
    commands = []

    for vlan in vlans:
        vlan_id = vlan["vlan_id"]
        name = vlan["name"]

        interface_name = f"VLAN{vlan_id}-{name}"

        command = (
            f"/interface vlan add "
            f"name={interface_name} "
            f"vlan-id={vlan_id} "
            f"interface=ether1"
        )

        commands.append(command)

    return commands


def main():
    print("=" * 55)
    print("MIKROTIK VLAN COMMAND GENERATOR")
    print("=" * 55)

    vlans = load_vlans()
    errors = validate_vlans(vlans)

    if errors:
        print("\nVALIDATION FAILED. No commands generated.")

        for error in errors:
            print("[ERROR]", error)

        return

    commands = generate_vlan_commands(vlans)

    print("\nVALIDATION PASSED")
    print("\nGENERATED ROUTEROS COMMANDS")
    print("-" * 55)

    for command in commands:
        print(command)

    print("\nTotal commands:", len(commands))
    print("\nCommand generation completed.")


if __name__ == "__main__":
    main()
