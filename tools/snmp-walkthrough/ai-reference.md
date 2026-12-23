# SNMP Equipment Walkthrough — structured AI reference

Applicable utility version: 2.1.1. Discovery schema: 1. Independent of RackCardStudio 0.10.0. This is a closed, model-independent functional usage specification. Use the documented CLI only; do not invent flags, OIDs, equipment capabilities or integration behavior. The [human-readable guide](README.md) provides operating instructions; the [schema reference](output-schema.md) describes the same JSON format. The [converter AI reference](../snmp-json-to-text/ai-reference.md) covers offline report generation.

## 1. Purpose, dependencies and boundaries

- Purpose: Read-only discovery for a single authorized SNMP agent; optional local MIB translation; resumable JSON results.
- Execution environment:
  - Reference: Home Assistant Terminal & SSH v10.6.0; separate from HA Core.
  - Installation: [official application instructions](https://github.com/home-assistant/app-ssh/blob/main/ssh/DOCS.md).
  - Python: 3.10 or later; standard library only.
  - Alpine `apks`: `python3`, `net-snmp-tools`.
  - Live dependencies: `snmpget`, `snmpgetnext`.
  - Local catalog dependency: `snmptranslate`.
  - No pip, HA Core, Docker, RCS or GitHub account required.
- Network operations:
  - Live: sequential GET and GETNEXT; no SET, GETBULK, subnet scans or automatic restart.
  - SNMPv3 may require extra protocol exchanges; command pacing is not a packet-rate limit.
  - Catalog-only, counter reset, help and profile listing: no equipment queries.
  - No uploads, telemetry or automatic publishing. Sharing is voluntary; review and sanitize data and filenames first.
- Credentials:
  - Net-SNMP private configuration (`~/.snmp/snmp.conf` by default, or `--config-dir`).
  - v1/v2c: `defCommunity`; v3: `defSecurityName`, `defSecurityLevel`, `defAuthType`, `defAuthPassphrase`, `defPrivType`, `defPrivPassphrase` as applicable.
  - Prefer authorized read-only SNMPv3 with authentication and privacy if supported. Never solicit or embed credentials in generated commands, shared files or reports. Do not include raw command diagnostics in reports.
- Safety: Read-only requests can freeze a defective agent; use narrow sections and independently monitor equipment on fragile hardware. Manual recovery may be necessary. No automatic IP reassignment detection. Do not assume timeouts imply power-off.

## 2. CLI interface

Command: `python3 snmp_walkthrough.py [options]`

Inputs (all option names are exact and case-sensitive):
- `--help`:
  - Type: flag; displays usage and exits.
- `--tool-version`:
  - Type: flag; outputs `2.1.1` and exits.
- `--list-profiles`:
  - Type: flag; prints profile membership and named section roots, then exits.
- `--target`:
  - Type: IPv4 or IPv6 address string; required for discovery/local catalog/counter reset; prompted if omitted.
  - Processing: canonicalized. Reject hostnames, ranges, scoped IPv6, multicast, unspecified and IPv4 all-ones broadcast.
  - Target only one explicitly selected IP, default agent port 161; no port option.
- `--identifier`:
  - Type: string; required for file operations, prompted if omitted.
  - Format: `[a-z0-9]+`; one nonempty lowercase ASCII alphanumeric token. No underscores, punctuation or spaces.
  - Existing file: re-enter exact identifier at confirmation prompt for all reuse/replacement modes. Wrong confirmation leaves file unchanged.
- `--output`:
  - Type: directory path; default `snmp-discovery` relative to working directory; created as needed.
  - Use private persistent storage, not `/config/www`.
- `--version`:
  - Type: enum string; values `1`, `2c`, `3`; default `3`.
- `--profile`:
  - Type: enum string; default `auto`; accepted values and exact section memberships in section 3.
  - `auto`: classify by recognized system description terms; a unique match selects its profile, ambiguity selects `identity`. Enterprise number alone is not equipment type.
- `--scope`:
  - Type: enum; `standard`, `private`, `both`; default `both`.
  - Controls selected objects; initial standard identity/health reads remain possible in every scope.
  - Standard rejects private roots, enterprise option and private exact GETs. Private rejects standard roots, named sections and nonprivate exact GETs.
- `--section`:
  - Type: repeatable enum; default empty; see section 3.
  - Selects named standard branches instead of profile default sections.
- `--root`, `--private-root`, `--get`:
  - Type: repeatable numeric OID strings; default empty.
  - Format: leading period; first arc 0, 1 or 2; 2–128 arcs; each arc 0–4294967295, no redundant leading zeros.
  - Narrow root accepted under `.1.3.6.1.2.1` with at least 7 arcs, `.1.3.6.1.4.1` with at least 8, other `.1.3.6.1` branches excluding arc 5 equal to 2 or 4 with at least 7, or `.1.2.840` with at least 5.
  - `--root`: non-enterprise subtree; `--private-root`: enterprise subtree; `--get`: exact scalar/table instance. Use actual observed instance suffix, normally `.0` for scalar.
  - Use `--profile identity` to avoid adding default profile branches to explicit roots or GETs. Scope restrictions apply.
- `--include-enterprise`:
  - Type: flag; default false; adds identified private enterprise subtree; if not identified, records limited outcome.
- `--exhaustive`:
  - Type: flag; default false; explicitly adds broad registered branches `.1.3.6.1.2`, `.1.3.6.1.3`, `.1.3.6.1.5`, `.1.3.6.1.6`, `.1.3.6.1.7`, `.1.2.840` and/or `.1.3.6.1.4` according to scope.
  - Not a guaranteed full OID inventory; potentially expensive. Never suggest as the default for fragile equipment.
- `--context`:
  - Type: string; optional; SNMPv3 only.
- `--config-dir`:
  - Type: existing directory path; optional; selects Net-SNMP configuration directory. Not stored in report.
- `--mib-dir`:
  - Type: repeatable existing directory paths; default empty; activates local catalog before live discovery.
- `--mibs`:
  - Type: Net-SNMP module selection string; default `ALL`.
- `--catalog`:
  - Type: flag; default false; enables local MIB catalog before live requests.
- Execution modes (mutually exclusive flags, default none):
  - `--catalog-only`: translate local MIBs into selected JSON without SNMP. Reject remote section/root/GET/enterprise/exhaustive/CPU selections.
  - `--recover-failed`: existing file required; only failed objects with attempts < 3, once per run, scope-filtered. No remote queries when no eligible failed objects. Does not retry completed objects.
  - `--reset-failed-attempts`: existing file required; reset failed counters to zero; retain results and historical errors; no remote queries. Then separately invoke recovery to retry.
  - `--fresh`: explicitly replace matching JSON after identifier confirmation. Archive earlier data manually if needed.

### 2.1 Protection options

All times are seconds. Numeric inputs must be finite and nonnegative; integer options reject fractional input. No automatic hardware restart. Defaults are starting values, not hardware-tested guarantees.
- `--delay`:
  - Type: Number.
  - Default: 1.
  - Validation: 0.5 minimum.
  - Effect: Minimum interval after each command finishes.
- `--branch-delay`:
  - Type: Number.
  - Default: 5.
  - Validation: 0 minimum.
  - Effect: Additional delay between selected objects.
- `--request-timeout`:
  - Type: Number.
  - Default: 10.
  - Validation: Strictly positive.
  - Effect: Net-SNMP response timeout; local command deadline = timeout × (retries + 1) + 2.
- `--retries`:
  - Type: Integer.
  - Default: 0.
  - Validation: 0 minimum.
  - Effect: Net-SNMP retries per command; can add traffic.
- `--slow-response`:
  - Type: Number.
  - Default: 0.
  - Validation: 0 disables.
  - Effect: Optional elapsed-response threshold; stop after a slow successful response has been processed.
- `--failure-limit`:
  - Type: Integer.
  - Default: 3.
  - Validation: 1 minimum.
  - Effect: Consecutive failed communication attempts including probes.
- `--recovery-delay`:
  - Type: Number.
  - Default: 300.
  - Validation: Strictly positive.
  - Effect: Wait before lightweight responsiveness probe.
- `--branch-seconds`:
  - Type: Number.
  - Default: 0.
  - Validation: 0 disables.
  - Effect: Branch duration checked between steps; current command/wait can extend it.
- `--max-requests`:
  - Type: Integer.
  - Default: 0.
  - Validation: 0 disables.
  - Effect: Limit network commands per execution, including identity and guards.
- `--max-seconds`:
  - Type: Number.
  - Default: 0.
  - Validation: 0 disables.
  - Effect: Network execution budget; do not start a command if deadline cannot fit.
- `--max-values`:
  - Type: Integer.
  - Default: 0.
  - Validation: 0 disables.
  - Effect: New in-scope values per section per execution.
- `--health-every`:
  - Type: Integer.
  - Default: 20.
  - Validation: 0 disables periodic checks.
  - Effect: Uptime check every N walk values and after each section if supported.
- `--cpu-threshold`:
  - Type: Number.
  - Default: 50.
  - Validation: 0–100 inclusive.
  - Effect: Percent; only applies when CPU OID configured.
- `--cpu-recovery`:
  - Type: Number.
  - Default: 120.
  - Validation: Strictly positive.
  - Effect: Wait before checking high CPU again.
- `--cpu-every`:
  - Type: Number.
  - Default: 60.
  - Validation: Strictly positive.
  - Effect: Interval between CPU checks; also check before first walk.
- `--max-definitions`:
  - Type: Integer.
  - Default: 0.
  - Validation: 0 disables.
  - Effect: Limit local definitions per cataloging execution; partial catalog when limited.
- `--cpu-oid`:
  - Type: exact valid numeric OID string; optional, default absent (CPU guard disabled).
  - Value expected: numeric 0–100, optionally with `%` suffix.
  - High CPU: wait and recheck; unreadable/malformed guard: suspend. Use known verified OID only.
- Fixed constraints: one command at a time; three failed attempts per object across runs until explicit reset.

## 3. Discovery profiles and named sections

Profile values are exact. The order below is the default standard walk order; all sections are candidates, not guaranteed equipment support.
- `auto`: unique description match or identity-only if uncertain.
- `identity`:
  - Default standard sections: none; identity GETs still apply.
- `generic`:
  - Default standard sections: `system`, `entity-sensors`, `entity-state`, `entity-inventory`.
- `switch`:
  - Default standard sections: `link-status`, `link-speed`, `poe-power`, `poe-status`, `vlan-pvid`, `entity-sensors`, `entity-state`, `entity-inventory`, `link-admin`, `link-name`, `link-speed-legacy`, `link-description`, `link-alias`, `bridge-ports`, `poe-admin`, `poe-port`, `vlans`, `lag`, `system`.
- `ups`:
  - Default standard sections: `ups-ident`, `ups-battery`, `ups-input`, `ups-output`, `ups-bypass`, `ups-alarms`, `ups-config`, `entity-sensors`, `entity-state`, `entity-inventory`, `system`.
- `nas`:
  - Default standard sections: `host-storage`, `host-processor`, `host-disks`, `host-devices`, `host-system`, `host-partitions`, `host-filesystems`, `entity-sensors`, `entity-state`, `entity-inventory`, `link-status`, `link-speed`, `link-admin`, `link-name`, `link-speed-legacy`, `link-description`, `link-alias`, `system`.
- `server`:
  - Default standard sections: `host-storage`, `host-processor`, `host-disks`, `host-devices`, `host-system`, `host-partitions`, `host-filesystems`, `entity-sensors`, `entity-state`, `entity-inventory`, `link-status`, `link-speed`, `link-admin`, `link-name`, `link-speed-legacy`, `link-description`, `link-alias`, `system`.
- `router`:
  - Default standard sections: `link-status`, `link-speed`, `link-admin`, `link-name`, `link-speed-legacy`, `link-description`, `link-alias`, `entity-sensors`, `entity-state`, `entity-inventory`, `system`, `ip`, `routing`.
- `access-point`:
  - Default standard sections: `link-status`, `link-speed`, `link-admin`, `link-name`, `link-speed-legacy`, `link-description`, `link-alias`, `entity-sensors`, `entity-state`, `entity-inventory`, `system`.
- `pdu`:
  - Default standard sections: `entity-sensors`, `entity-state`, `entity-inventory`, `power-energy`, `power-attributes`, `power-battery`, `system`.
- `environment`:
  - Default standard sections: `entity-sensors`, `entity-state`, `entity-inventory`, `system`.
- `printer`:
  - Default standard sections: `printer`, `entity-sensors`, `entity-state`, `entity-inventory`, `system`.

Named section values (`--section`, repeatable):
- `system`:
  - Root: `.1.3.6.1.2.1.1`.
  - Purpose: System information.
- `link-status`:
  - Root: `.1.3.6.1.2.1.2.2.1.8`.
  - Purpose: Interface operational status.
- `link-speed`:
  - Root: `.1.3.6.1.2.1.31.1.1.1.15`.
  - Purpose: Interface high-speed (Mbps).
- `link-admin`:
  - Root: `.1.3.6.1.2.1.2.2.1.7`.
  - Purpose: Interface administrative status.
- `link-name`:
  - Root: `.1.3.6.1.2.1.31.1.1.1.1`.
  - Purpose: Interface name.
- `link-speed-legacy`:
  - Root: `.1.3.6.1.2.1.2.2.1.5`.
  - Purpose: Interface speed (bps).
- `link-description`:
  - Root: `.1.3.6.1.2.1.2.2.1.2`.
  - Purpose: Interface description.
- `link-alias`:
  - Root: `.1.3.6.1.2.1.31.1.1.1.18`.
  - Purpose: Interface alias.
- `interfaces`:
  - Root: `.1.3.6.1.2.1.2`.
  - Purpose: Additional interface details and counters.
- `interface-extensions`:
  - Root: `.1.3.6.1.2.1.31`.
  - Purpose: Additional interface extensions.
- `vlan-pvid`:
  - Root: `.1.3.6.1.2.1.17.7.1.4.5.1.1`.
  - Purpose: Q-BRIDGE-MIB port PVID.
- `vlans`:
  - Root: `.1.3.6.1.2.1.17.7`.
  - Purpose: Q-BRIDGE-MIB VLAN information.
- `bridge-ports`:
  - Root: `.1.3.6.1.2.1.17.1.4`.
  - Purpose: Bridge-port to interface mapping.
- `bridge`:
  - Root: `.1.3.6.1.2.1.17`.
  - Purpose: Additional bridging information.
- `lag`:
  - Root: `.1.3.6.1.2.1.127`.
  - Purpose: Link aggregation.
- `poe-port`:
  - Root: `.1.3.6.1.2.1.105.1.1`.
  - Purpose: PoE port information.
- `poe-status`:
  - Root: `.1.3.6.1.2.1.105.1.1.1.6`.
  - Purpose: PoE detection status per port.
- `poe-admin`:
  - Root: `.1.3.6.1.2.1.105.1.1.1.3`.
  - Purpose: PoE administrative state per port.
- `poe-power`:
  - Root: `.1.3.6.1.2.1.105.1.3`.
  - Purpose: PoE main power information.
- `entity-sensors`:
  - Root: `.1.3.6.1.2.1.99`.
  - Purpose: Physical sensor values.
- `entity-inventory`:
  - Root: `.1.3.6.1.2.1.47.1.1`.
  - Purpose: Physical inventory.
- `entity-state`:
  - Root: `.1.3.6.1.2.1.131`.
  - Purpose: Physical entity state.
- `ups-ident`:
  - Root: `.1.3.6.1.2.1.33.1.1`.
  - Purpose: UPS identification.
- `ups-battery`:
  - Root: `.1.3.6.1.2.1.33.1.2`.
  - Purpose: UPS battery.
- `ups-input`:
  - Root: `.1.3.6.1.2.1.33.1.3`.
  - Purpose: UPS input.
- `ups-output`:
  - Root: `.1.3.6.1.2.1.33.1.4`.
  - Purpose: UPS output.
- `ups-bypass`:
  - Root: `.1.3.6.1.2.1.33.1.5`.
  - Purpose: UPS bypass.
- `ups-alarms`:
  - Root: `.1.3.6.1.2.1.33.1.6`.
  - Purpose: UPS alarms.
- `ups-config`:
  - Root: `.1.3.6.1.2.1.33.1.9`.
  - Purpose: UPS configuration (read only).
- `host-system`:
  - Root: `.1.3.6.1.2.1.25.1`.
  - Purpose: Host system resources.
- `host-storage`:
  - Root: `.1.3.6.1.2.1.25.2`.
  - Purpose: Host storage and memory.
- `host-devices`:
  - Root: `.1.3.6.1.2.1.25.3.2`.
  - Purpose: Host device inventory.
- `host-processor`:
  - Root: `.1.3.6.1.2.1.25.3.3`.
  - Purpose: Host processor load.
- `host-disks`:
  - Root: `.1.3.6.1.2.1.25.3.6`.
  - Purpose: Host disks.
- `host-partitions`:
  - Root: `.1.3.6.1.2.1.25.3.7`.
  - Purpose: Host partitions.
- `host-filesystems`:
  - Root: `.1.3.6.1.2.1.25.3.8`.
  - Purpose: Host filesystems.
- `host-processes`:
  - Root: `.1.3.6.1.2.1.25.4`.
  - Purpose: Host running software (optional).
- `host-process-performance`:
  - Root: `.1.3.6.1.2.1.25.5`.
  - Purpose: Host process performance (optional).
- `ip`:
  - Root: `.1.3.6.1.2.1.4`.
  - Purpose: IP information (can contain large tables).
- `routing`:
  - Root: `.1.3.6.1.2.1.4.24`.
  - Purpose: IP forwarding/routing tables (optional).
- `tcp`:
  - Root: `.1.3.6.1.2.1.6`.
  - Purpose: TCP information (optional).
- `udp`:
  - Root: `.1.3.6.1.2.1.7`.
  - Purpose: UDP information (optional).
- `printer`:
  - Root: `.1.3.6.1.2.1.43`.
  - Purpose: Printer MIB.
- `power-energy`:
  - Root: `.1.3.6.1.2.1.229`.
  - Purpose: Energy object monitoring.
- `power-attributes`:
  - Root: `.1.3.6.1.2.1.230`.
  - Purpose: Power attributes.
- `power-battery`:
  - Root: `.1.3.6.1.2.1.233`.
  - Purpose: Battery monitoring.

Private selection:
- Default both/private scope: explicit roots plus candidate readable local definitions in identified enterprise, if not identity-only and no explicit roots/sections/GETs or exhaustive mode. Exclude notification and inaccessible definitions.
- Built-in TP-Link candidates: switch profile, description matching T1600G-52PS and enterprise `.1.3.6.1.4.1.11863`; same selection restrictions. Candidates are not guarantees for any firmware.
  - GET roots/instances: `.1.3.6.1.4.1.11863.6.56.1.1.1.1.0`, `.1.3.6.1.4.1.11863.6.56.1.1.1.3.0`, `.1.3.6.1.4.1.11863.6.56.1.1.1.4.0`.
  - GETNEXT roots/instances: `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.2`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.3`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.4`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.7`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.8`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.9`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.10`, `.1.3.6.1.4.1.11863.6.56.1.1.2.1.1.11`, `.1.3.6.1.4.1.11863.6.58.1.4.1.2`, `.1.3.6.1.4.1.11863.6.58.1.4.1.3`, `.1.3.6.1.4.1.11863.6.58.1.4.1.4`, `.1.3.6.1.4.1.11863.6.58.1.4.1.5`, `.1.3.6.1.4.1.11863.6.9.1.3.2.1.3`, `.1.3.6.1.4.1.11863.6.9.1.3.2.1.4`, `.1.3.6.1.4.1.11863.6.9.1.3.2.1.5`.
- No private results or metadata does not establish absence of private capabilities. Select known roots or local manufacturer MIBs; do not guess OIDs.

## 4. Operational behavior

- File naming:
  - One permanent UTF-8 JSON per IP and token; canonical IP periods/colons replaced with underscores; append `_` + token + `.json`.
  - Example: `192_0_2_10_switch1.json`, `2001_db8__1_ups1.json`.
  - Same IP different token: independent investigation; per-IP lock still prohibits concurrent discovery in the same terminal environment.
  - No automatic equipment fingerprinting. User confirms reuse and remains responsible for address ownership, including DHCP changes. Identity values are observations, not verification.
  - Stale lock after forced termination: verify no live process before manually removing reported lock directory. Does not coordinate with other pollers or containers.
- Initial identity: GET `.1.3.6.1.2.1.1.1.0`, `.1.3.6.1.2.1.1.2.0`, `.1.3.6.1.2.1.1.3.0` (description, object ID, uptime); at least one usable response required. Unknown automatic profile without selected objects: limited, request manual profile.
- Resume: checkpoints commit successful in-scope values and cursor atomically. With no explicit selection use saved plan. Explicit profile/section/root/GET can add or select matching objects; scope filters selected plan. Skip completed/empty objects and normal failed objects. Pending/interrupted/in-progress resume from saved cursor. Limits and operator interruption do not consume failure attempts.
- Timeout: record failed object and retain values; wait recovery delay; probe a previously readable lightweight identity OID, preferring valid uptime. Successful response clears failure streak; continue remaining objects. Reaching configured failure limit stops with saved progress. Protocol/format errors mark object failed. Uptime rollback suspends for inspection; no identity assertion or automatic recovery restart.
- CPU guard: when enabled, query known CPU value before first walk and at configured interval; high CPU waits; missing/invalid CPU stops. Guard adds traffic.
- Catalog: optional local MIB translation, incomplete if missing imports, ambiguous symbols, diagnostics or limit. Definitions do not assert observed agent support. No trap receiver. Notification-only OID is not pollable current state.
- Terminal activity: current operation and counts; elapsed display for long work, countdown for known waits, interactive updates once per second and periodic redirected output; no extra SNMP traffic. Ctrl+C or terminal exit: resume saved checkpoint; abrupt termination may leave stale lock.
- Exit codes:
  - 0: selected operation completed with no outstanding discovery work, or requested local operation completed.
  - 2: suspended/partial/limited investigation, or CLI validation error.
  - 1: cancellation/local execution error. Read status/reason in JSON; exit code alone is not sufficient.

## 5. JSON schema (version 1)

- Format: UTF-8 JSON object; timestamps ISO 8601 UTC; OIDs numeric strings with leading period; unknown metadata null; no credentials/config paths/context in settings.
- Top-level fields:
  - `schema_version`: integer, 1.
  - `tool_version`: string, current writer version.
  - `ip`: canonical IP string; `identifier`: lowercase alphanumeric token.
  - `created_at`, `updated_at`: UTC strings.
  - `status`: enum `pending`, `in-progress`, `complete`, `partial`, `limited`, `suspended`.
  - `reason`: string or null.
  - `identity`: map OID → value record; also present in standard values.
  - `settings`: map of latest non-sensitive CLI options and selected profile; not an automatic replay of all prior command flags.
  - `standard`: map OID → value record, non-private observations.
  - `private`: map OID → value record, under `.1.3.6.1.4`.
  - `catalog_status`: optional enum `in-progress`, `complete`, `partial`.
  - `mib_catalog`: map OID → metadata record.
  - `notifications`: map OID → metadata record, definitions only, not received traps.
  - `progress`: map `get:<oid>` or `walk:<oid>` → progress record.
  - `errors`: array of historical error records.
  - `statistics`: object:
    - `requests`, `responses`, `runs`: cumulative integer counts; runs includes catalog runs.
    - `elapsed_seconds`: cumulative live network execution seconds.
- Value record:
  - `oid`: exact instance OID string.
  - `snmp_type`: Net-SNMP type label or null.
  - `raw_value`: raw textual payload, not converted.
  - `raw_response`: original OID/value line with continuations.
  - `retrieved_at`: UTC timestamp.
  - `group`: standard or enterprise grouping.
  - `object_oid`: longest matching definition OID or null.
  - `instance`: relative suffix string or null; not proof of index semantics.
  - Latest observation per exact OID; overlapping branches do not create duplicates. Progress references are not historical snapshots.
- Metadata record:
  - `oid`, `mib`, `object`, `access`, `syntax`, `units`, `description`, `index_definition`, `definition`: OID and textual fields; unresolved metadata may be null; `definition` is raw translated block.
  - `enumerations`: map label → integer, may be empty.
  - `notification`: boolean.
  - Interpret table indexes through parent INDEX/AUGMENTS definitions; do not invent index meaning.
- Progress record:
  - `name`, `root`, `description`: strings.
  - `exact`: boolean (true GET, false GETNEXT).
  - `status`: enum `pending`, `in-progress`, `completed`, `empty`, `interrupted`, `failed`.
  - `cursor`: root initially; last saved successful OID thereafter.
  - `attempts`: failed attempts since explicit reset; recovery eligible only below 3.
  - `oids`: unique array of observed OID strings; resolve through standard/private maps.
  - `started_at`, `finished_at`: UTC timestamps or null.
  - Empty: no in-scope response, not proof of unsupported hardware. Outstanding: all statuses except completed/empty.
- Error record:
  - `at`: UTC timestamp.
  - `kind`: diagnostic category, e.g. `communication`, `object`, `health`, `cpu`, `identity`, `uptime`, `catalog`, `slow-response`.
  - `oid`: OID or null.
  - `message`: controlled diagnostic string. History is retained after successful recovery. No raw command stderr.

## 6. Valid usage patterns

Examples use reserved documentation addresses. Use the actual selected IP, token, authorized local credential configuration and appropriate profile. Re-enter identifier for existing files. Retain the original protocol/context/config directory on subsequent live runs.

```sh
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --profile identity
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --profile switch --section link-status --delay 2 --max-requests 30 --max-values 20
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --catalog-only --mib-dir /config/snmp-mibs
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --profile identity --scope private --private-root .1.3.6.1.4.1.11863.6.56.1.1.2.1.1.7
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --reset-failed-attempts
python3 snmp_walkthrough.py --target 192.0.2.10 --identifier switch1 --recover-failed
```

- AI interpretation requirements:
  - Distinguish observed raw data, MIB metadata and inference; preserve unknowns, source units, counter widths and timestamps. Do not treat a cached uptime as proof of current power or missing fan trap as healthy fan state.
  - Never present a notification definition as a current measurement. The TP-Link fan notification `.1.3.6.1.4.1.11863.6.3.2.3` is not a pollable RPM value.
  - Do not claim the tool generates HA entities, builds polling engines, detects IP reassignment or uploads anything. Use the [support guide](../README.md) to understand separate equipment integration work.
  - Do not generate a new scan or suggest retrying unstable equipment without appropriate user authorization and protective settings.

**Outstanding limitation:** Native Net-SNMP executables were unavailable in my testing environment, so the discovery tests used simulated agent responses. Physical equipment testing is still required.

Terminal & SSH execution has not been live-verified. No guarantees of complete discovery or hardware stability.
