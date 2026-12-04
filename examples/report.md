# Network configuration audit

**Devices:** 3 · **Checks:** 15 · **Passed:** 10 · **Failed:** 5

| Device | Platform | Control | Result |
| --- | --- | --- | --- |
| core-sw-01 | Cisco IOS XE (simulated) | MGMT-01: SSH is the only listed management protocol | PASS |
| core-sw-01 | Cisco IOS XE (simulated) | TIME-01: At least two distinct NTP servers are configured | PASS |
| core-sw-01 | Cisco IOS XE (simulated) | LOG-01: At least one remote syslog target is configured | PASS |
| core-sw-01 | Cisco IOS XE (simulated) | SNMP-01: SNMP is disabled or uses v3 | PASS |
| core-sw-01 | Cisco IOS XE (simulated) | BACKUP-01: Configuration backups are enabled | PASS |
| branch-fw-01 | FortiGate (simulated) | MGMT-01: SSH is the only listed management protocol | PASS |
| branch-fw-01 | FortiGate (simulated) | TIME-01: At least two distinct NTP servers are configured | FAIL |
| branch-fw-01 | FortiGate (simulated) | LOG-01: At least one remote syslog target is configured | FAIL |
| branch-fw-01 | FortiGate (simulated) | SNMP-01: SNMP is disabled or uses v3 | PASS |
| branch-fw-01 | FortiGate (simulated) | BACKUP-01: Configuration backups are enabled | PASS |
| access-sw-02 | Cisco IOS XE (simulated) | MGMT-01: SSH is the only listed management protocol | FAIL |
| access-sw-02 | Cisco IOS XE (simulated) | TIME-01: At least two distinct NTP servers are configured | PASS |
| access-sw-02 | Cisco IOS XE (simulated) | LOG-01: At least one remote syslog target is configured | PASS |
| access-sw-02 | Cisco IOS XE (simulated) | SNMP-01: SNMP is disabled or uses v3 | FAIL |
| access-sw-02 | Cisco IOS XE (simulated) | BACKUP-01: Configuration backups are enabled | FAIL |
