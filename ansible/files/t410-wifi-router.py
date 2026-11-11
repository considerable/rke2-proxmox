#!/usr/bin/python3
"""Maintain T410 station DHCP and explicit wired/Wi-Fi routing."""
import fcntl
import ipaddress
import json
import os
from pathlib import Path
import subprocess
import sys
import time

CONFIG = Path("/etc/t410-wifi/router.json")
STATE = Path("/run/t410-wifi")
LEASE = STATE / "lease.json"
HEALTH = STATE / "health.json"
MODE = STATE / "mode.json"


def run(*args, check=True):
    return subprocess.run(args, text=True, capture_output=True, check=check)


def ip(*args, check=True):
    return run("ip", *map(str, args), check=check)


def write_json(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data) + "\n")
    temp.replace(path)


def read_json(path, fallback):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        return fallback


def clear_rule(priority):
    while ip("rule", "del", "priority", priority, check=False).returncode == 0:
        pass


def lease_event(config):
    iface = config["wifi_interface"]
    if os.environ.get("interface") != iface:
        raise SystemExit("Unexpected DHCP interface")
    reason = os.environ.get("reason")
    if reason == "PREINIT":
        ip("link", "set", iface, "up")
        return
    old = read_json(LEASE, {})
    if reason in {"BOUND", "RENEW", "REBIND", "REBOOT", "TIMEOUT"}:
        address = str(ipaddress.IPv4Address(os.environ["new_ip_address"]))
        subnet = ipaddress.IPv4Network(
            address + "/" + os.environ["new_subnet_mask"], strict=False
        )
        gateway = str(ipaddress.IPv4Address(os.environ["new_routers"].split()[0]))
        if gateway != config["wired_gateway"] or str(subnet) != config["lan_subnet"]:
            raise SystemExit("Wi-Fi must use the configured home LAN and router")
        if ipaddress.IPv4Address(gateway) not in subnet:
            raise SystemExit("DHCP gateway is outside the assigned subnet")
        if address in config["guest_addresses"] or address == config["wired_address"]:
            raise SystemExit("DHCP address conflicts with the lab")
        if old.get("address") != address and old.get("address"):
            ip("addr", "del", old["cidr"], "dev", iface, check=False)
        cidr = address + "/" + str(subnet.prefixlen)
        # Keep the main LAN route on vmbr0 for de-NATed guest replies.
        ip("addr", "replace", cidr, "dev", iface, "noprefixroute")
        ip("route", "replace", "table", "410", str(subnet),
           "dev", iface, "src", address)
        ip("route", "replace", "table", "410", "default",
           "via", gateway, "dev", iface, "src", address)
        if old.get("address") != address:
            clear_rule(10410)
            ip("rule", "add", "priority", "10410", "from", address + "/32", "table", "410")
        write_json(LEASE, dict(address=address, gateway=gateway, cidr=cidr, subnet=str(subnet)))
        return
    if reason in {"EXPIRE", "FAIL", "RELEASE", "STOP"}:
        clear_rule(10410)
        ip("route", "flush", "table", "410", check=False)
        if old.get("cidr"):
            ip("addr", "del", old["cidr"], "dev", iface, check=False)
        LEASE.unlink(missing_ok=True)


def firewall(config):
    for address in config["guest_addresses"]:
        # Exact rules are idempotent and scoped to the three existing guests.
        rules = [
            ["-t", "nat", "POSTROUTING", "-s", address + "/32",
             "-o", config["wifi_interface"], "-j", "MASQUERADE"],
            ["FORWARD", "-i", config["bridge"], "-o", config["wifi_interface"],
             "-s", address + "/32", "-j", "ACCEPT"],
            ["FORWARD", "-i", config["wifi_interface"], "-o", config["bridge"],
             "-d", address + "/32", "-m", "conntrack",
             "--ctstate", "ESTABLISHED,RELATED", "-j", "ACCEPT"],
        ]
        for rule in rules:
            prefix = []
            if rule[:2] == ["-t", "nat"]:
                prefix, rule = rule[:2], rule[2:]
            chain, *arguments = rule
            if run("iptables", "-w", "3", *prefix, "-C", chain, *arguments,
                   check=False).returncode != 0:
                run("iptables", "-w", "3", *prefix, "-A", chain, *arguments)


def reconcile(config):
    bridge = config["bridge"]
    wired = config["wired_address"]
    gateway = config["wired_gateway"]
    iface = config["wifi_interface"]
    ip("route", "replace", "table", "411", config["lan_subnet"],
       "dev", bridge, "src", wired)
    ip("route", "replace", "table", "411", "default", "via", gateway,
       "dev", bridge, "src", wired)
    rules = json.loads(ip("-j", "rule", "show").stdout)
    if not any(r.get("priority") == 10411 for r in rules):
        ip("rule", "add", "priority", "10411", "from", wired + "/32", "table", "411")
    defaults = json.loads(ip("-j", "route", "show", "default").stdout)
    for route in defaults:
        if route.get("dev") == bridge and route.get("gateway") == gateway and not route.get("metric"):
            ip("route", "del", "default", "via", gateway, "dev", bridge)
    ip("route", "replace", "default", "via", gateway, "dev", bridge,
       "src", wired, "metric", "100")
    firewall(config)
    lease = read_json(LEASE, {})
    health = read_json(HEALTH, {"failures": 0, "successes": 0, "active": "wired"})
    carrier = Path("/sys/class/net") / config["wired_interface"] / "carrier"
    try:
        wired_ok = carrier.read_text().strip() == "1"
    except OSError:
        wired_ok = False
    if wired_ok:
        wired_ok = any(
            run("ping", "-n", "-I", wired, "-c", "1", "-W", "2", target,
                check=False).returncode == 0 for target in config["probe_addresses"]
        )
    health["successes"] = health["successes"] + 1 if wired_ok else 0
    health["failures"] = 0 if wired_ok else health["failures"] + 1
    force_wifi = read_json(STATE / "force-wifi.json", {}).get("until", 0) > time.time()
    wifi_ready = bool(lease) and run("wpa_cli", "-i", iface, "status",
                                    check=False).stdout.find("wpa_state=COMPLETED") >= 0
    if wifi_ready and (not wired_ok or force_wifi):
        wifi_ready = any(
            run("ping", "-n", "-I", lease["address"], "-c", "1", "-W", "2", target,
                check=False).returncode == 0 for target in config["probe_addresses"]
        )
    active = health["active"]
    if not wifi_ready:
        active = "wired"
    elif force_wifi or health["failures"] >= 3:
        active = "wifi"
    elif health["successes"] >= 3:
        active = "wired"
    if active == "wifi":
        ip("route", "replace", "default", "via", lease["gateway"], "dev", iface,
           "onlink", "src", lease["address"], "metric", "50")
        # The router DNS address shares the guest LAN. Guests explicitly route it via PVE.
        ip("route", "replace", gateway + "/32", "dev", iface,
           "src", lease["address"])
    else:
        ip("route", "del", "default", "dev", iface, "metric", "50", check=False)
        ip("route", "del", gateway + "/32", "dev", iface, check=False)
    health["active"] = active
    health["checked_at"] = int(time.time())
    write_json(HEALTH, health)
    write_json(MODE, {"active": active, "wifi_address": lease.get("address")})
    print("Active uplink:", active)


def main():
    STATE.mkdir(mode=0o755, exist_ok=True)
    config = json.loads(CONFIG.read_text())
    with (STATE / "router.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        action = sys.argv[1]
        if action == "lease":
            lease_event(config)
        elif action == "reconcile":
            reconcile(config)
        elif action == "test-wifi":
            write_json(STATE / "force-wifi.json", {"until": time.time() + 90})
            reconcile(config)
        elif action == "end-test":
            (STATE / "force-wifi.json").unlink(missing_ok=True)
            health = read_json(HEALTH, {"active": "wired"})
            health.update(successes=3, failures=0)
            write_json(HEALTH, health)
            reconcile(config)
        else:
            raise SystemExit("Unknown action")


if __name__ == "__main__":
    main()
