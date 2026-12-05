#!/usr/bin/env python3
"""
- Continuously rotates the Tor exit node as fast as Tor allows
- Colored output for readability
"""

import time
import sys
import requests
from stem import Signal
from stem.control import Controller

CONTROL_PORT = 9051
SOCKS_PROXY = "socks5h://127.0.0.1:9050"
CONTROL_PASSWORD = None  # set hashed password string if using password auth, else None for cookie auth

PROXIES = {"http": SOCKS_PROXY, "https": SOCKS_PROXY}

IP_CHECK_URLS = [
    "http://icanhazip.com",
    "https://api.ipify.org?format=json",
    "https://check.torproject.org/api/ip",
]

# ---- Colors ----
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    CYAN = "\033[96m"
    MAGENTA = "\033[95m"
    GRAY = "\033[90m"


def info(msg):
    print(f"{C.CYAN}[*]{C.RESET} {msg}")
def warn(msg):
    print(f"{C.YELLOW}[!]{C.RESET} {msg}")
def success(msg):
    print(f"{C.GREEN}[+]{C.RESET} {msg}")
def unchanged(msg):
    print(f"{C.GRAY}[~]{C.RESET} {msg}")
def error(msg):
    print(f"{C.RED}[!]{C.RESET} {msg}")

def get_current_ip(timeout=12, retries=2):
    for url in IP_CHECK_URLS:
        for attempt in range(retries):
            try:
                resp = requests.get(url, proxies=PROXIES, timeout=timeout)
                resp.raise_for_status()
                if "api/ip" in url or "format=json" in url:
                    return resp.json().get("IP", resp.text.strip())
                return resp.text.strip()
            except Exception:
                time.sleep(1)
                continue
    return None


def rotate_and_wait(controller):
    controller.signal(Signal.NEWNYM)
    wait_time = controller.get_newnym_wait()
    if wait_time > 0:
        warn(f"Tor cooldown: {C.BOLD}{wait_time:.1f}s{C.RESET} until circuit is ready...")
        time.sleep(wait_time)
    time.sleep(0.5)


def main():
    try:
        with Controller.from_port(port=CONTROL_PORT) as controller:
            controller.authenticate(password=CONTROL_PASSWORD) if CONTROL_PASSWORD else controller.authenticate()

            print(f"{C.MAGENTA}{C.BOLD}{'='*50}{C.RESET}")
            print(f"{C.MAGENTA}{C.BOLD}   TOR IP ROTATOR{C.RESET}")
            print(f"{C.MAGENTA}{C.BOLD}{'='*50}{C.RESET}\n")

            info("Connected to Tor control port.")
            info("Rotating as fast as Tor allows (no fixed interval).\n")

            current_ip = get_current_ip()
            print(f"{C.CYAN}[*] Starting IP: {C.BOLD}{current_ip or 'could not determine'}{C.RESET}\n")

            count = 0
            while True:
                rotate_and_wait(controller)
                count += 1

                new_ip = get_current_ip()
                timestamp = time.strftime("%H:%M:%S")

                if new_ip is None:
                    error(f"Rotation #{count} @ {C.GRAY}{timestamp}{C.RESET} -> could not verify new IP")
                elif new_ip == current_ip:
                    unchanged(f"Rotation #{count} @ {C.GRAY}{timestamp}{C.RESET} -> unchanged: {new_ip}")
                else:
                    success(f"Rotation #{count} @ {C.GRAY}{timestamp}{C.RESET} -> New IP: {C.BOLD}{C.GREEN}{new_ip}{C.RESET}")
                    current_ip = new_ip

    except KeyboardInterrupt:
        print(f"\n{C.YELLOW}[*] Stopped by user.{C.RESET}")
        sys.exit(0)
    except Exception as e:
        error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
