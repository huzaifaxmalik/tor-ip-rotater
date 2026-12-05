# 🧅 Tor IP Rotator

A lightweight Python tool that continuously rotates your Tor exit node (new circuit) at the fastest rate Tor's own `NEWNYM` cooldown allows — with live, color-coded terminal feedback showing each new IP as it's assigned

Built for penetration testers and bug bounty hunters who want to route content-discovery traffic (`ffuf`, `gobuster`, `dirsearch`, etc.) through rotating Tor exit nodes to reduce the impact of IP-based rate limiting during authorized engagements only

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

# Usage
1. Edit `/etc/tor/torc` to insert/uncomment:
    
    ```
    ControlPort 9051
    CookieAuthentication 1
    ```
    
2. Start tor service: `sudo systemctl start tor`
3. Run IP rotater python script: `sudo python3 ip_rotater.py`
