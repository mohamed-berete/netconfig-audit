# NetConfig Audit

An offline Python CLI that checks normalized network configuration snapshots against a small baseline. It turns a repetitive review into a report that shows **which device failed which check**.

The demo uses three fictional devices labelled Cisco IOS XE and FortiGate. It does not connect to equipment, parse vendor-native configuration files, collect credentials, or change settings. The platform labels are descriptive; the same rules run against the normalized fields for all devices.

## Run the demo

Requires Python 3.10 or later. No third-party packages are needed.

```bash
python -m netconfig_audit examples/inventory.json
python -m netconfig_audit examples/inventory.json --format json
python -m unittest discover -s tests -v
```

On Windows, if you use the Python launcher, replace `python` with `py -3` in the commands above.

The demo intentionally reports **5 findings across 3 devices and 15 checks**. See the [rendered Markdown report](examples/report.md), [JSON output](examples/report.json), and [sample inventory](examples/inventory.json).

## What it checks

| Control | Baseline |
| --- | --- |
| MGMT-01 | SSH is the only listed management protocol. |
| TIME-01 | At least two distinct NTP targets are present. |
| LOG-01 | At least one remote syslog target is present. |
| SNMP-01 | SNMP is disabled or uses v3. |
| BACKUP-01 | Configuration backups are marked enabled. |

These are example rules, not a compliance standard. For example, a configured syslog target does not prove that logs arrive, and a backup flag does not prove that a restore works.

## Input and integration

The input is a JSON object with `schema_version: 1` and a non-empty `devices` array. Each device has a unique name, a platform label, lists of management protocols, NTP targets and syslog targets, an SNMP version, and a backup flag. The sample inventory shows all fields.

The CLI writes the report to standard output and invalid-input errors to standard error. Exit codes: **0** = all checks pass; **1** = report generated with findings; **2** = invalid input or command. The Markdown output is intended for review; the JSON output can be consumed by an automation job.

**En bref :** ce projet illustre comment automatiser une vérification d’exploitation réseau avec Python, à partir de données fictives et sans connexion à un équipement.
