# SNMP JSON-to-text converter — structured AI reference

Applicable input schema: 1. Compatible with SNMP Walkthrough 2.1.1 output. Independent offline utility. See [human-readable guide](README.md) and [discovery JSON schema](../snmp-walkthrough/output-schema.md). Use only the documented interface.

## Interface

Command: `python3 snmp_json_to_text.py INPUT [options]`

- Environment:
  - Python 3.10+ standard library; compatible terminal including Terminal & SSH reference environment.
  - No Net-SNMP, HA Core, RCS, credentials or network required.
- `INPUT`:
  - Type: path; required positional argument.
  - Content: UTF-8 discovery JSON, schema version 1; expected standard/private/identity/catalog/notifications/progress/errors/statistics structures.
  - Source file: never modified. Incompatible or malformed input rejected; not a JSON repair tool.
- `--output`:
  - Type: path; optional; default input filename with `.txt` extension.
  - Validation: separate file, suffix `.txt` (case-insensitive); parent directory must exist.
  - Existing file: reject unless `--overwrite` supplied.
- `--section`:
  - Type: enum string; optional; default `all`; single selection.
  - Accepted values:
    - `all`: every section.
    - `summary`: status, reason, settings, statistics and catalog status.
    - `identity`: retrieved system identification values.
    - `standard`: non-private OID observations.
    - `private`: private OID observations.
    - `notifications`: local notification definitions, not actual events.
    - `mib-catalog`: local metadata and translated definitions.
    - `progress`: selected objects and saved progress.
    - `errors`: historical errors.
    - `outstanding`: all progress records except completed/empty.
- `--overwrite`:
  - Type: flag; default false; explicitly replace existing text output, never source JSON.
- `--help`: flag; displays usage.

## Outputs and behavior

- Success: UTF-8 sectioned TXT, preserves raw values, timestamps and available metadata; missing metadata labeled not established. Numeric OID order. Exit 0 with output path.
- Invalid input/output or IO error: exit 1 with error; CLI parsing errors exit 2.
- Privacy: local processing only; never uploads. Reports may contain private equipment information. Sharing is voluntary; inspect and sanitize both filenames and report contents before publishing.
- Interpretation: text is discovery evidence, not a live sensor feed. Missing value or notification does not establish hardware absence or health. Do not invent units, indexes or inferred values.

```sh
python3 snmp_json_to_text.py /config/snmp-discovery/192_0_2_10_switch1.json --section outstanding
```
