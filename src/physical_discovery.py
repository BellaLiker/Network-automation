
import socket
import subprocess
from datetime import datetime

DEVICES = [
    {
        "hostname": "UCG-MAX",
        "ip": "192.168.1.1",
        "port": 443,
    }
]

def check_device(device):
    ip = device["ip"]

    print(f"\nChecking {device['hostname']} ({ip})")

    ping_result = subprocess.run(
        ["ping", "-n", "2", "-w", "2000", ip],
        capture_output=True,
        text=True
    )

    ping_ok = ping_result.returncode == 0

    try:
        with socket.create_connection(
            (ip, device["port"]), timeout=3
        ):
            port_ok = True
    except OSError:
        port_ok = False

    print(f"Ping: {'ONLINE' if ping_ok else 'FAILED'}")
    print(f"HTTPS: {'OPEN' if port_ok else 'CLOSED/UNREACHABLE'}")

    return {
        "hostname": device["hostname"],
        "ip": ip,
        "ping": ping_ok,
        "https": port_ok,
        "checked_at": datetime.now().astimezone().isoformat()
    }

if __name__ == "__main__":
    print("=" * 45)
    print("PHYSICAL NETWORK DISCOVERY")
    print("=" * 45)

    for device in DEVICES:
        check_device(device)
