"""Resource contract shared by the Web control plane and the standalone node."""
import ipaddress
import re

DEFAULT_RESOURCES = {"vcpus": 2, "memory_mib": 4096, "data_gib": 10}
_RANGES = {"vcpus": (1, 64), "memory_mib": (512, 262144), "data_gib": (1, 2048)}
_PRIVATE = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def _port_range(value):
    start, _, end = value.partition("-")
    return int(start), int(end or start)


def private_networks(entries):
    """Accept RFC 1918 addresses, aligned prefixes and exact IPv4 endpoints."""
    if not isinstance(entries, list) or len(entries) > 128:
        raise ValueError("Invalid private network list")
    for entry in entries:
        if not isinstance(entry, str) or not re.fullmatch(
                r"[0-9.]{7,15}(?:/[1-9][0-9]?|:[1-9][0-9]{0,4}(?:-[1-9][0-9]{0,4})?)?", entry):
            raise ValueError("Expected a private IPv4 address, CIDR, IP:port or IP:start-end")
        address, _, port = entry.partition(":")
        network = ipaddress.IPv4Network(address)
        if port:
            start, end = _port_range(port)
            if not 1 <= start <= end <= 65535:
                raise ValueError("Expected a private IPv4 endpoint with an ascending port range within 1–65535")
        if not any(network.subnet_of(block) for block in _PRIVATE):
            raise ValueError("Only RFC 1918 networks can be allowed")
    return list(dict.fromkeys(entries))


def private_routes(entries):
    """Convert a validated policy into networks and IPv4 addresses with port bounds."""
    networks, endpoints = [], []
    for entry in entries:
        address, separator, port = entry.partition(":")
        if separator:
            endpoints.append((ipaddress.IPv4Address(address), *_port_range(port)))
        else:
            networks.append(ipaddress.IPv4Network(address))
    return networks, endpoints


def validate_resources(value: dict) -> dict:
    if not isinstance(value, dict) or value.keys() != _RANGES.keys():
        raise ValueError("Expected vcpus, memory_mib and data_gib")
    for name, (low, high) in _RANGES.items():
        if type(value[name]) is not int or not low <= value[name] <= high:
            raise ValueError(f"{name} must be an integer between {low} and {high}")
    return {name: value[name] for name in _RANGES}


def validate_docker(value, capabilities=None):
    """Only the controller can turn a count into device identifiers."""
    if (not isinstance(value, dict) or not {"user", "network", "gpu_count"} <= value.keys()
            or value.keys() - {"user", "network", "gpu_count", "private_network", "private_networks", "ssh"}
            or value["user"] not in ("root", "agent") or type(value["network"]) is not bool
            or type(value["gpu_count"]) is not int or not 0 <= value["gpu_count"] <= 64):
        raise ValueError("Invalid Docker policy")
    ssh = value.get("ssh", False)
    if type(ssh) is not bool or (ssh and not value["network"]):
        raise ValueError("SSH requires networking")
    enabled = value.get("private_network", False)
    networks = private_networks(value.get("private_networks", []))
    if type(enabled) is not bool or (enabled and (not value["network"] or not networks)):
        raise ValueError("Private access requires networking and an allowlist")
    if capabilities is not None:
        if value["user"] == "root" and capabilities.get("root") is False:
            raise ValueError("This sandbox requires the non-root agent user")
        if value["network"] and capabilities.get("network") is not True:
            raise ValueError("Public proxy unavailable")
        if ssh and capabilities.get("ssh") is not True:
            raise ValueError("SSH proxy unavailable")
        if enabled and capabilities.get("private_network") is not True:
            raise ValueError("Private proxy unavailable")
        if enabled and any(":" in entry for entry in networks) and capabilities.get("private_endpoints") is not True:
            raise ValueError("IP:port entries and port ranges require an updated execution worker")
        if value["gpu_count"] > capabilities.get("gpu_count", 0):
            raise ValueError("Insufficient Kata GPUs")
    policy = {key: value[key] for key in ("user", "network", "gpu_count")}
    if ssh:
        policy["ssh"] = True
    if enabled or networks:
        policy.update(private_network=enabled, private_networks=networks)
    return policy
