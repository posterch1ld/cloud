#!/usr/bin/env python3
"""Turn a firewall yaml into ufw commands.  usage: firewall_to_ufw.py FILE [--private-only]"""
import ipaddress, sys, yaml

path = sys.argv[1]
private_only = "--private-only" in sys.argv
rules = (yaml.safe_load(open(path)) or {}).get("rules", [])
errors = []
for r in rules:
    name = r.get("name", "?")
    try:
        port = int(r["port"])
        assert 1 <= port <= 65535
    except Exception:
        errors.append(f"{name}: bad port"); continue
    proto = r.get("protocol", "tcp")
    if proto not in ("tcp", "udp"):
        errors.append(f"{name}: protocol must be tcp or udp"); continue
    for s in r.get("sources", []):
        try:
            net = ipaddress.ip_network(s)
        except ValueError:
            errors.append(f"{name}: bad CIDR {s}"); continue
        if private_only and not net.is_private:
            errors.append(f"{name}: {s} is a PUBLIC address. Private servers must only allow private ranges.")
            continue
        src = "any" if net.prefixlen == 0 else s
        print(f"ufw allow from {src} to any port {port} proto {proto}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
