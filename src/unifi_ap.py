
from getpass import getpass
from netmiko import ConnectHandler

AP = {
   "device_type": "linux",  
    "host": "192.168.1.160",
    "port": 22,
    "timeout": 15,
}

def collect_ap_information():
    print("=" * 50)
    print("UNIFI U6 PRO AUTOMATION")
    print("=" * 50)

    username = input("SSH Username: ")
    password = getpass("SSH Password: ")

    device = {
        **AP,
        "username": username,
        "password": password,
    }

    connection = None

    try:
        print("\nConnecting to U6 Pro...")

        connection = ConnectHandler(**device)

        print("SSH connection successful!")

        print("\nCollecting AP information...")

        output = connection.send_command("info")

        print("\n" + "=" * 50)
        print("U6 PRO DEVICE INFORMATION")
        print("=" * 50)

        print(output)

        print("\nAutomation completed successfully!")

    except Exception as error:
        print(f"\nAutomation failed: {error}")

    finally:
        if connection:
            connection.disconnect()
            print("\nSSH connection closed.")

if __name__ == "__main__":
    collect_ap_information()
