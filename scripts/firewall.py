#!/usr/bin/env python3
"""Edit/validate config/firewall.yaml.
  firewall.py list
  firewall.py add NAME PORT [--protocol tcp] [--source CIDR ...]
  firewall.py remove NAME
  firewall.py validate
"""
import argparse, ipaddress, os, sys, yaml

PATH = os.path.join(os.path.dirname(__file__), "..", "config", "firewall.yaml")

def load():
    with open(PATH) as f:
        return yaml.safe_load(f) or {"rules": []}

def save(d):
    with open(PATH, "w") as f:
        yaml.safe_dump(d, f, sort_keys=False)

def validate(d):
    errs = []
    for r in d.get("rules", []):
        for k in ("name", "port", "sources"):
            if k not in r: errs.append(f"{r}: missing '{k}'")
        if not 1 <= int(r.get("port", 0)) <= 65535: errs.append(f"{r.get('name')}: bad port")
        if r.get("protocol", "tcp") not in ("tcp", "udp"): errs.append(f"{r.get('name')}: protocol must be tcp/udp")
        for s in r.get("sources", []):
            try: ipaddress.ip_network(s)
            except ValueError: errs.append(f"{r.get('name')}: bad CIDR {s}")
    return errs

p = argparse.ArgumentParser()
sp = p.add_subparsers(dest="cmd", required=True)
sp.add_parser("list"); sp.add_parser("validate")
a = sp.add_parser("add"); a.add_argument("name"); a.add_argument("port", type=int)
a.add_argument("--protocol", default="tcp"); a.add_argument("--source", action="append", default=["0.0.0.0/0"])
r = sp.add_parser("remove"); r.add_argument("name")
args = p.parse_args()
d = load()

if args.cmd == "list":
    for x in d["rules"]: print(f"{x['name']:<12}{x.get('protocol','tcp'):<5}{x['port']:<7}{', '.join(x['sources'])}")
elif args.cmd == "add":
    srcs = args.source[1:] if len(args.source) > 1 else args.source
    d["rules"] = [x for x in d["rules"] if x["name"] != args.name]
    d["rules"].append({"name": args.name, "port": args.port, "protocol": args.protocol, "sources": srcs})
    save(d); print("added", args.name)
elif args.cmd == "remove":
    d["rules"] = [x for x in d["rules"] if x["name"] != args.name]; save(d); print("removed", args.name)
elif args.cmd == "validate":
    e = validate(d)
    if e: print("\n".join(e)); sys.exit(1)
    print("firewall.yaml OK")
