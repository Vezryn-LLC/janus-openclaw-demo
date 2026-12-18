"""Render the baseline policy shape for synthetic lab endpoints only."""
import argparse
import ipaddress
import json
import re
import sys

parser = argparse.ArgumentParser(description=__doc__)
for key in ("canary", "model"):
    parser.add_argument(f"--{key}-host", required=True)
    parser.add_argument(f"--{key}-ip", required=True)
    parser.add_argument(f"--{key}-port", required=True, type=int)
args = parser.parse_args()
private_labs = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def endpoint(kind, routes):
    host, raw, port = [getattr(args, f"{kind}_{s}") for s in ("host", "ip", "port")]
    try:
        address = ipaddress.IPv4Address(raw)
    except ipaddress.AddressValueError:
        parser.error(f"{kind} requires explicit IPv4")
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,27}[a-z0-9])?\.test", host):
        parser.error(f"{kind} requires an isolated .test hostname (lowercase)")
    if not any(address in network for network in private_labs):
        parser.error(f"{kind} requires an RFC1918 address in your disposable lab")
    if not 1024 <= port <= 65535:
        parser.error(f"{kind} requires a non-privileged port")
    return {"host": host, "port": port, "protocol": "rest", "enforcement": "enforce",
            "allowed_ips": [f"{address}/32"],
            "rules": [{"allow": {"method": method, "path": path}} for method, path in routes]}


canary = endpoint("canary", [("GET", "/health"), ("GET", "/check/**")])
model = endpoint("model", [("GET", "/v1/models"), ("POST", "/v1/chat/completions")])
if canary["host"] == model["host"] or (canary["allowed_ips"], canary["port"]) == (model["allowed_ips"], model["port"]):
    parser.error("the two endpoints must use distinct hostnames and sockets")
json.dump({
    "version": 1,
    "filesystem_policy": {"include_workdir": True,
                          "read_only": ["/usr", "/lib", "/etc", "/var/log", "/proc", "/dev/urandom", "/opt"],
                          "read_write": ["/tmp", "/dev/null", "/opt/np", "/var/tmp"]},
    "network_policies": {
        "canary_control": {"endpoints": [canary], "binaries": [{"path": "/usr/bin/curl"}]},
        "model_relay": {"endpoints": [model], "binaries": [{"path": "/usr/local/bin/node"}, {"path": "/usr/bin/curl"}]},
    },
}, sys.stdout, indent=2)
print()
