
from getpass import getpass
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException
from netmiko.exceptions import NetmikoAuthenticationException


def connect_mikrotik():

    print("=" * 50)
    print("MIKROTIK NETWORK AUTOMATION")
    print("=" * 50)

    username = input("Username: ")
    password = getpass("Password: ")

    device = {
        "device_type": "mikrotik_routeros",
        "host": "192.168.42.128",
        "username": username,
        "password": password,
        "port": 22,
        "timeout": 15,
    }

    connection = None

    try:
        print("\nConnecting to MikroTik...")

        connection = ConnectHandler(**device)

        print("SSH connection successful!")

        commands = {
            "IDENTITY": "/system identity print",
            "ROUTEROS VERSION": "/system resource print",
            "INTERFACES": "/interface print",
            "IP ADDRESSES": "/ip address print",
        }

        for title, command in commands.items():

            print("\n" + "=" * 50)
            print(title)
            print("=" * 50)

            output = connection.send_command(command)

            print(output)

        print("\nAutomation completed successfully!")

    except NetmikoAuthenticationException:
        print("ERROR: Username or password is incorrect.")

    except NetmikoTimeoutException:
        print("ERROR: Connection timed out. Check IP and SSH.")

    except Exception as error:
        print(f"ERROR: {error}")

    finally:
        if connection:
            connection.disconnect()
            print("\nSSH connection closed.")


if __name__ == "__main__":
    connect_mikrotik()
