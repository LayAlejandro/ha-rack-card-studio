# SNMP Equipment Walkthrough

Version 2.1.1

The walkthrough investigates one SNMP-enabled device using equipment-specific discovery profiles, controlled read-only queries and resumable local JSON storage. It helps identify useful measurements, configuration objects and notification definitions before developing Home Assistant entities. It is independent of RackCardStudio and does not install or generate integrations.

The [structured AI reference](ai-reference.md) provides a model-independent usage specification for AI-assisted discovery.

## 1. Operating principles and precautions

Use only equipment you own or are authorized to administer. Supply one IPv4 or IPv6 address and one equipment identifier. Network scans, address ranges and hostnames are not supported. Select a profile for the type of device; the profile is not an inventory or an identity guarantee.

Even read-only SNMP can overload equipment, particularly older firmware. An agent may become unresponsive without rebooting, and the operator may have to restore access or manually reset the equipment. Start with identification and small targeted sections on unfamiliar or fragile equipment. Observe equipment health independently, use a maintenance window where necessary, and investigate persistent failures rather than repeatedly resetting equipment to complete a walkthrough. A successful lightweight request does not establish that all objects are safe to query.

The utility sends individual GET and GETNEXT commands sequentially. It does not send SET or GETBULK commands. SNMPv3 may exchange additional protocol packets for engine discovery and authentication. A command delay is not an exact packet-rate limit.

## 2. Execution environment and installation

The reference environment is Home Assistant **Terminal & SSH v10.6.0**. Follow the [official Terminal & SSH installation and configuration instructions](https://github.com/home-assistant/app-ssh/blob/main/ssh/DOCS.md) to install the application. Its web terminal runs in the application container, with access to `/config`; this is not the Home Assistant Core Python environment.

Use the application's supported `apks` configuration to make the required Alpine packages available, retaining other configured options and packages:

```yaml
apks:
  - python3
  - net-snmp-tools
```

Apply the application's configuration and restart that application if required by its instructions. Verify the dependencies in the terminal:

```sh
python3 --version
command -v snmpget snmpgetnext snmptranslate
```

Python 3.10 or later and its standard library are sufficient. No pip packages, Core container access, Docker access or host SSH are required. `snmptranslate` is required only for local MIB analysis. Package availability depends on the app's Alpine repositories; check the [Alpine package index](https://pkgs.alpinelinux.org/packages?name=net-snmp-tools) if a package cannot be located. Other Linux terminals with the same dependencies can also run the utility.

Download the utility directory from this repository and place it in a private persistent directory accessible from the terminal, for example `/config/snmp-tools/snmp-walkthrough/`. Do not put discovery data or credentials in `/config/www`. Open the terminal in the utility directory and run:

```sh
python3 snmp_walkthrough.py --tool-version
python3 snmp_walkthrough.py --help
python3 snmp_walkthrough.py --list-profiles
```

These commands do not contact equipment. The default report directory is `snmp-discovery` relative to the current directory; use `--output` to specify a private persistent location.

## 3. SNMP access and credentials

Configure authorized read-only access on the equipment according to its documentation. Prefer SNMPv3 with authentication and encryption when supported. The default protocol is v3; the standard UDP agent port is 161. The utility relies on Net-SNMP's private configuration file, normally `~/.snmp/snmp.conf`, or a directory explicitly selected with `--config-dir`. Use permissions accessible only to the operator. On Terminal & SSH, choose persistent private storage for configuration that must survive app restarts.

Example SNMPv3 `snmp.conf` (substitute authorized credentials and the equipment's supported algorithms):

```text
defSecurityName YOUR_READ_ONLY_USER
defSecurityLevel authPriv
defAuthType SHA
defAuthPassphrase YOUR_AUTH_PASSPHRASE
defPrivType AES
defPrivPassphrase YOUR_PRIVACY_PASSPHRASE
```

For v1/v2c, use `defCommunity YOUR_READ_ONLY_COMMUNITY` in the same private file and select the protocol with `--version`. Use a trusted management network. The private enterprise MIB tree is not related to the community named `private`; standard MIBs are not related to the community named `public`. The `--context` option is for SNMPv3 contexts only. Do not put passwords, communities or passphrases in command-line options, filenames, examples or shared reports. The utility does not copy credential files or raw command diagnostics into its output.

## 4. Identification and profiles

The initial GET requests retrieve `sysDescr.0`, `sysObjectID.0` and `sysUpTime.0` individually when available. A usable response is needed before discovery proceeds. Uptime supports equipment protection, not identity verification. Automatic profile selection matches recognized equipment terms in `sysDescr`; an uncertain match selects identity-only unless the operator provides explicit sections or OIDs. An enterprise number does not establish equipment type.

| Profile | Candidate information |
| --- | --- |
| `identity` | System identity only unless explicit OIDs are selected |
| `generic` | System and physical inventory, state and sensors |
| `switch` | Interfaces, speeds, PoE, bridging, VLANs, LAG and physical sensors |
| `ups` | Battery, input/output, bypass, alarms, configuration and sensors |
| `nas` | Host storage, disks, partitions, filesystems, CPU, memory, sensors and interfaces |
| `server` | Host resources, storage, processors, inventory and interfaces |
| `router` | Interfaces, IP, routing and physical sensors |
| `access-point` | Interfaces and physical sensors; wireless details may require vendor MIBs |
| `pdu` | Energy, power attributes, battery and physical sensors |
| `environment` | Physical inventory, sensor and entity state |
| `printer` | Printer status and consumables, inventory and sensors |

`--list-profiles` shows the actual standard section names and numeric roots. These are candidate objects, not assertions of support. Use `--profile` to override automatic selection.

### Standard and private discovery

The default `--scope both` includes relevant standard sections and targeted manufacturer-specific candidates, when available. `standard` and `private` restrict the selected walk objects; initial identity and health checks still use standard OIDs. For the TP-Link T1600G-52PS description and matching enterprise, the switch profile includes candidate private PoE, DLDP and LACP OIDs from the [reference example](../examples/tp-link-t1600g-52ps-v4/README.md). Hardware revisions and access permissions may differ. The same model is not treated as an identity fingerprint.

When local MIB metadata is available for the reported enterprise, the default profile can select readable object definitions; notification-only and inaccessible definitions are excluded. Explicit sections or roots restrict this automatic selection. If neither known candidates nor readable vendor definitions are available, private discovery requires supplied roots or MIBs. It does not automatically walk all enterprises. An empty private result does not establish that there are no private objects.

`--include-enterprise` explicitly walks the enterprise identified by `sysObjectID`. `--exhaustive` explicitly adds broad registered standard branches and/or the private subtree according to scope. This can be very expensive; it is not the default and is not a guarantee of covering every registered OID outside these roots. Use on equipment known to tolerate it, or select narrower roots and optional limits. Explicit roots and exact GETs may be used with the selected profile; select `identity` to avoid default profile walks.

## 5. Discovery files and user-selected identifiers

Each investigation uses one JSON file named with the canonical IP address followed by a user-chosen token. The token accepts only ASCII lowercase letters `a-z` and digits `0-9`, at least one character. Periods and colons in the IP are replaced with underscores; the extension remains `.json`. For example:

```text
192_0_2_10_switch1.json
192_0_2_10_switch2.json
2001_db8__1_ups1.json
```

Different identifiers on the same IP produce independent files. The IP and identifier can be supplied via `--target` and `--identifier` or entered at the prompts. When the named file exists, re-enter the identifier to confirm reuse, including recovery or reset operations. `--fresh` explicitly replaces the selected file after confirmation; archive any previous data first if needed. No equipment fingerprint or periodic identity matching is performed. The operator is responsible for ensuring the address still belongs to the intended equipment, especially when DHCP is used or an address changes during an unattended run. The identifier protects file selection, not equipment identity.

The JSON contains metadata, retrieved values, MIB definitions, notifications, progress, errors and statistics. A successful in-scope response and its resume cursor are saved together through atomic replacement. Temporary checkpoint files are transient. A per-IP lock prevents simultaneous discovery within the same terminal environment, even with different identifiers. If a process is forcibly killed and leaves a lock in the system temporary directory, verify that no process is running before manually removing the reported lock directory. Coordinate separately with any poller running in another environment; this utility does not control Home Assistant polling.

See the [output schema](output-schema.md) and the independent [JSON-to-text converter](../snmp-json-to-text/README.md).

## 6. Practical workflows

Replace documentation IPs, credentials paths and identifiers with your own values. The examples use the same output directory so discovery can resume. If credentials are already configured in the normal Net-SNMP location, omit `--config-dir`.

### 6.1 First run on fragile equipment

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 \
  --version 3 --profile identity --config-dir /config/snmp-private
```

Review the result and equipment health before attempting a narrow section. This deliberately small sample stops without losing its position:

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 \
  --version 3 --profile switch --section link-status --delay 2 \
  --max-requests 30 --max-values 20 --config-dir /config/snmp-private
```

Re-enter `switch1` when prompted. Repeat the same selected section without limits when appropriate to continue from the stored cursor. For other objects choose new sections or roots; completed selected objects are not repeated. When no explicit profile, section or root is supplied on resumption, the saved plan is used. Explicit profile or section selections add/select matching objects and do not discard other saved progress.

### 6.2 UPS and NAS discovery

```sh
python3 snmp_walkthrough.py --target 192.0.2.20 --identifier ups1 --profile ups --version 2c
python3 snmp_walkthrough.py --target 192.0.2.30 --identifier nas1 --profile nas
```

For an unidentified device, supply `--profile auto` (the default) or an explicit type. To select only the battery and output groups, use `--section ups-battery --section ups-output`.

### 6.3 Offline MIB analysis and targeted vendor discovery

Obtain the correct manufacturer MIBs and required imports from the equipment vendor. Place them in a local directory. Cataloging uses Net-SNMP translation without contacting any equipment. The IP and token select the JSON file that will receive the metadata, even if the equipment is offline.

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 \
  --catalog-only --mib-dir /config/snmp-mibs
```

Inspect the metadata and notification definitions with the converter. Use the same file for discovery, for example a TP-Link private PoE column:

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 \
  --profile identity --scope private --private-root .1.3.6.1.4.1.11863.6.56.1.1.2.1.1.7 \
  --config-dir /config/snmp-private
```

Use `--get` for an exact numeric scalar instance (often ends in `.0`) or table instance. `--root` selects a narrow standard/registered subtree; `--private-root` selects a narrow private subtree. `--catalog` or `--mib-dir` also performs local cataloging before a live run. Missing imports, ambiguous definitions and translation diagnostics can make metadata incomplete; numeric OIDs and raw data remain usable. Local MIB cataloging is optional. Do not treat a missing translation as missing device support.

## 7. Protection, pacing and recovery

The defaults allow a successful walkthrough to run for hours or days without arbitrary pauses or required user interaction. They are conservative starting values, not a guarantee that a particular agent can tolerate discovery. All time settings are seconds; optional limits use `0` to disable them.

| Option | Default | Meaning |
| --- | ---: | --- |
| `--delay` | 1 | Minimum interval after a command finishes; minimum 0.5 |
| `--branch-delay` | 5 | Additional delay between selected objects/branches |
| `--request-timeout` | 10 | Net-SNMP response timeout; local command deadline includes retries and 2 seconds overhead |
| `--retries` | 0 | Net-SNMP internal retries per command; increasing this can add traffic |
| `--slow-response` | 0 | Optional elapsed-command abort threshold, disabled |
| `--failure-limit` | 3 | Consecutive failed responsiveness/communication attempts before stopping |
| `--recovery-delay` | 300 | Wait five minutes before a lightweight responsiveness check |
| `--health-every` | 20 | Uptime check after this many walk values and after a section, when supported; 0 disables periodic checks |
| `--cpu-oid` | unset | Optional known exact CPU percent OID; disabled by default |
| `--cpu-threshold` | 50 | Maximum CPU percentage before waiting |
| `--cpu-every` | 60 | CPU check interval and initial guard before walking |
| `--cpu-recovery` | 120 | Wait before checking high CPU again |
| `--max-requests` | 0 | Network commands per execution, including identity and health checks |
| `--max-seconds` | 0 | Network execution time budget; no new command if its deadline cannot fit |
| `--branch-seconds` | 0 | Optional branch elapsed limit checked between walk steps |
| `--max-values` | 0 | New values per section per execution |
| `--max-definitions` | 0 | Maximum local MIB definitions per cataloging run |

Single-command execution and the three failed attempts per object are fixed. The branch duration is checked at walk boundaries; a current request or recovery/CPU wait may extend it. A time or value limit suspends the run with its saved cursor; it does not consume a failed-object attempt. If CPU is configured, the value must represent 0-100 percent (integer/decimal, optionally followed by `%`). High CPU suspends walking and is checked after the independent 120-second interval. Unreadable or malformed CPU data suspends the run rather than guessing. Guard requests themselves add traffic.

### 7.1 Communication failure

A failed walk request is recorded against the object; its previously collected values and cursor remain intact. On a timeout the utility waits 300 seconds before checking a previously successful lightweight identity OID, preferring uptime when available. A valid response resets the consecutive failure count and the walkthrough continues with the remaining selected objects; the failed object stays available for targeted recovery. Three consecutive communication failures (the initial failure plus failed probes by default) stop the run. Protocol/format errors are recorded as object failures, not endlessly retried. Uptime rollback suspends discovery for inspection because it may indicate management subsystem reinitialization or counter rollover; the operator may resume manually. The utility never restarts or modifies equipment.

### 7.2 Resume and retry

Run again with the same IP, identifier, protocol, appropriate credentials/context and output directory. Confirm by re-entering the identifier. Normal discovery selects pending/interrupted objects and skips completed and failed objects. A partially completed walk resumes at the last saved successful OID. If the operator needs to restore equipment access, do so before resuming. Results from before a reset are historical observations; the utility does not assert they are current.

To retry only failed objects, each at most once in that execution:

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --recover-failed
```

Each object has three total failed attempts across executions, including the original failure. Exhausted objects remain in the JSON and are excluded from ordinary recovery. If no eligible failed objects remain, recovery performs no equipment queries. To explicitly permit another set of attempts after a firmware or permissions change, reset only failed counters (no network traffic), then invoke recovery:

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --reset-failed-attempts
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --recover-failed
```

Use the same SNMP configuration options for live recovery as for the original discovery. Resetting counters does not delete values, reset completed objects or erase errors. Do not reset counters repeatedly without investigating the failure.

### 7.3 Terminal activity

Operations lasting more than 30 seconds display the current section or operation, collected value/request counts and elapsed time. Known long waits show a countdown (for example, `Communication failures 1/3; waiting to check responsiveness | 285s remaining`). The interactive terminal updates once per second on the same line; redirected output uses periodic lines instead. Timers generate no SNMP traffic. Ctrl+C suspends the current operation; a previously committed checkpoint is recoverable even after abrupt process interruption. A terminal/app shutdown may terminate the process, so confirm progress and resume as needed.

## 8. Command reference and reports

`--help` lists all command options. `--tool-version` prints 2.1.1, and `--list-profiles` lists the equipment profiles. `--target`, `--identifier`, `--output`, `--version`, `--profile`, `--scope`, `--section`, `--root`, `--private-root`, `--get`, `--include-enterprise`, `--exhaustive`, `--context`, `--config-dir`, `--catalog`, `--catalog-only`, `--mib-dir` (repeatable) and `--mibs` (default `ALL`) are described above. The mutually exclusive modes are `--fresh`, `--catalog-only`, `--recover-failed` and `--reset-failed-attempts`. The protective options are in section 7. `--output` defaults to `snmp-discovery`.

The native output is JSON only. The [schema](output-schema.md) defines all fields and progress statuses. The [converter](../snmp-json-to-text/README.md) produces human-readable sections without changing the source. Exit code 0 means the selected investigation has no outstanding work or the requested local operation completed; 2 indicates a suspended/partial investigation or command-line usage error; 1 indicates cancellation or a local execution error. Read the saved status and reason to distinguish incomplete results. Successful completion of a branch means its accessible boundary was reached, not that every conceivable equipment capability was discovered.

## 9. Equipment interpretation and Home Assistant

A live numeric system uptime indicates that the management subsystem responded; a cached uptime does not establish current power, and failure to respond does not establish power-off. Fan speed, fan status, power-supply health or battery health may be readable through standard or private MIBs, or only reported by notifications. Trap definitions describe events, not pollable values. For example the TP-Link fan notification OID `1.3.6.1.4.1.11863.6.3.2.3` is not a current fan RPM reading. If a device only provides notifications, a separately configured receiver is needed. Do not deliberately provoke a fault. A missing notification does not establish normal operation; keep state unknown without evidence.

Consult the [developer help and support guide](../README.md) for entity creation, unit/enum interpretation, controlled polling, caching, recovery and practical examples. RackCardStudio reads Home Assistant data; the source integration owns telemetry and equipment communication.

## 10. Privacy, testing and limitations

Both utilities process and store results locally. The walkthrough contacts only the selected IP for SNMP; the converter and local cataloging do not contact equipment. The utilities do not upload results, telemetry, credentials or usage statistics to GitHub or elsewhere. No account or connection to GitHub is required to run them. Sharing results with RackCardStudio GitHub is entirely optional. A report may contain actual IPs, MACs, serial numbers, device names, VLANs, routing and sensitive values supplied by the equipment. Review and sanitize both JSON and generated text before sharing; keep filenames and files private too. Do not commit unredacted reports or credentials.

Run the simulated regression tests from this directory:

```sh
python3 -m unittest -v test_snmp_walkthrough.py
```

**Outstanding limitation:** Native Net-SNMP executables were unavailable in my testing environment, so the discovery tests used simulated agent responses. Physical equipment testing is still required.

The Terminal & SSH environment and hardware stability have not been live-verified for this utility. SNMP visibility depends on firmware, access views, context and installed MIB definitions. The code cannot guarantee safe discovery on defective equipment, detect IP reassignment, or retrieve information exclusively delivered through unsolicited notifications. The utility is licensed under the repository's [GNU GPLv3](../../LICENSE).

### References

- [Net-SNMP GETNEXT](https://www.net-snmp.org/docs/man/snmpgetnext.html), [common command options](https://www.net-snmp.org/docs/man/snmpcmd.html), [local translation](https://www.net-snmp.org/docs/man/snmptranslate.html), [configuration](https://www.net-snmp.org/docs/man/snmp.conf.html), [trap receiver configuration](https://www.net-snmp.org/docs/man/snmptrapd.conf.html).
- [IANA SMI number registry](https://www.iana.org/assignments/smi-numbers/smi-numbers.xhtml).
- [UPS-MIB RFC 1628](https://www.rfc-editor.org/rfc/rfc1628), [HOST-RESOURCES-MIB RFC 2790](https://www.rfc-editor.org/rfc/rfc2790), [IF-MIB RFC 2863](https://www.rfc-editor.org/rfc/rfc2863), [Q-BRIDGE-MIB RFC 4363](https://www.rfc-editor.org/rfc/rfc4363), [POWER-ETHERNET-MIB RFC 3621](https://www.rfc-editor.org/rfc/rfc3621), [ENTITY-SENSOR-MIB RFC 3433](https://www.rfc-editor.org/rfc/rfc3433).
