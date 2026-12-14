
from getpass import getpass

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoTimeoutException,
    NetmikoAuthenticationException,
)

from src.vlans import load_vlans, validate_vlans
from src.vlan_generator import generate_vlan_commands


ROUTER = {
    "device_type": "mikrotik_routeros",
    "host": "192.168.42.128",
    "port": 22,
    "timeout": 15,
}


def show_deployment_plan(vlans, existing_config):
    print("\nCURRENT ROUTER VLAN CONFIGURATION")
    print("-" * 50)
    print(existing_config or "No existing VLAN configuration found.")

    print("\nPROPOSED VLAN DEPLOYMENT PLAN")
    print("-" * 50)

    commands = generate_vlan_commands(vlans)

    for command in commands:
        print("[PLAN]", command)

    print(f"\nTotal proposed VLANs: {len(vlans)}")


def main():
    print("=" * 55)
    print("NETWORK AUTOMATION - VLAN DEPLOYMENT ENGINE")
    print("MODE: DRY RUN (READ ONLY)")
    print("=" * 55)

    # 1. Load and validate configuration
    try:
        vlans = load_vlans()
    except Exception as error:
        print(f"ERROR: Cannot load VLAN configuration: {error}")
        return

    errors = validate_vlans(vlans)

    if errors:
        print("\nVALIDATION FAILED. Deployment cancelled.")
        for error in errors:
            print("[ERROR]", error)
        return

    print(f"\nValidation passed: {len(vlans)} VLANs")

    # 2. Get credentials
    username = input("MikroTik username: ")
    password = getpass("MikroTik password: ")

    device = {
        **ROUTER,
        "username": username,
        "password": password,
    }

    connection = None

    try:
        # 3. Connect to router
        print("\nConnecting to MikroTik...")
        connection = ConnectHandler(**device)
        print("SSH connection successful!")

        # 4. Read current router configuration
        print("\nRunning pre-check...")
        identity = connection.send_command(
            "/system identity print"
        )

        existing_vlans = connection.send_command(
            "/interface vlan print detail"
        )

        print("\nROUTER IDENTITY")
        print(identity)

        # 5. Show plan only - no changes applied
        show_deployment_plan(vlans, existing_vlans)

        print("\nDRY RUN COMPLETED.")
        print("No router configuration was changed.")

    except NetmikoAuthenticationException:
        print("ERROR: Authentication failed.")

    except NetmikoTimeoutException:
        print("ERROR: Router connection timed out.")

    except Exception as error:
        print(f"ERROR: {error}")

    finally:
        if connection:
            connection.disconnect()
            print("\nSSH connection closed.")


if __name__ == "__main__":
    main()
