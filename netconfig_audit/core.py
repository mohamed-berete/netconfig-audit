"""Validate snapshot input, evaluate rules, and render reports."""

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Device:
    name: str
    platform: str
    management_protocols: tuple[str, ...]
    ntp_servers: tuple[str, ...]
    syslog_targets: tuple[str, ...]
    snmp_version: str
    config_backup_enabled: bool


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    passes: Callable[[Device], bool]


RULES = (
    Rule("MGMT-01", "SSH is the only listed management protocol",
         lambda d: set(d.management_protocols) == {"ssh"}),
    Rule("TIME-01", "At least two distinct NTP servers are configured",
         lambda d: len(set(d.ntp_servers)) >= 2),
    Rule("LOG-01", "At least one remote syslog target is configured",
         lambda d: bool(d.syslog_targets)),
    Rule("SNMP-01", "SNMP is disabled or uses v3",
         lambda d: d.snmp_version in {"disabled", "v3"}),
    Rule("BACKUP-01", "Configuration backups are enabled",
         lambda d: d.config_backup_enabled),
)


def _string(raw: dict[str, Any], key: str, where: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError(f"{where}.{key} must be a non-empty printable string")
    return value.strip()


def _strings(raw: dict[str, Any], key: str, where: str) -> tuple[str, ...]:
    value = raw.get(key)
    if not isinstance(value, list) or not all(
        isinstance(s, str) and s.strip() and s.isprintable() for s in value
    ):
        raise ValueError(f"{where}.{key} must be an array of non-empty printable strings")
    items = tuple(s.strip().lower() for s in value)
    if key == "management_protocols":
        return items
    hosts = tuple(s.rstrip(".") for s in items)
    if any(not s or any(c.isspace() for c in s) for s in hosts):
        raise ValueError(f"{where}.{key} contains an invalid target label")
    return hosts


def load_devices(data: Any) -> list[Device]:
    if not isinstance(data, dict):
        raise ValueError("the inventory must be a JSON object")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError("schema_version must be the integer 1")
    rows = data.get("devices")
    if not isinstance(rows, list) or not rows:
        raise ValueError("devices must be a non-empty array")
    devices = []
    seen = set()
    for i, raw in enumerate(rows):
        where = f"devices[{i}]"
        if not isinstance(raw, dict):
            raise ValueError(f"{where} must be an object")
        name = _string(raw, "name", where)
        if name.casefold() in seen:
            raise ValueError(f"{where}.name must be unique")
        seen.add(name.casefold())
        backup = raw.get("config_backup_enabled")
        if type(backup) is not bool:
            raise ValueError(f"{where}.config_backup_enabled must be a boolean")
        snmp = _string(raw, "snmp_version", where).lower()
        if snmp not in {"disabled", "v1", "v2c", "v3"}:
            raise ValueError(f"{where}.snmp_version must be disabled, v1, v2c, or v3")
        devices.append(Device(name, _string(raw, "platform", where),
                              _strings(raw, "management_protocols", where),
                              _strings(raw, "ntp_servers", where),
                              _strings(raw, "syslog_targets", where), snmp, backup))
    return devices


def audit(devices: list[Device]) -> dict[str, Any]:
    rows = []
    failures = 0
    devices_with_findings = 0
    for device in devices:
        checks = [{"id": rule.id, "title": rule.title,
                   "status": "PASS" if rule.passes(device) else "FAIL"}
                  for rule in RULES]
        failed = sum(check["status"] == "FAIL" for check in checks)
        failures += failed
        devices_with_findings += bool(failed)
        rows.append({"name": device.name, "platform": device.platform, "checks": checks})
    total = sum(len(row["checks"]) for row in rows)
    return {
        "summary": {"devices": len(rows), "checks": total,
                    "passed": total - failures, "failed": failures,
                    "devices_with_findings": devices_with_findings},
        "devices": rows,
    }


def _cell(value: str) -> str:
    return "".join(f"&#{ord(char)};" if char in "\\&|<>`*_[]!~" else char
                   for char in value)


def markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# Network configuration audit", "",
        f'**Devices:** {s["devices"]} · **Checks:** {s["checks"]} · '
        f'**Passed:** {s["passed"]} · **Failed:** {s["failed"]}', "",
        "| Device | Platform | Control | Result |",
        "| --- | --- | --- | --- |",
    ]
    for row in report["devices"]:
        for check in row["checks"]:
            control = f'{check["id"]}: {check["title"]}'
            lines.append(f'| {_cell(row["name"])} | {_cell(row["platform"])} | '
                         f'{control} | {check["status"]} |')
    return "\n".join(lines)
