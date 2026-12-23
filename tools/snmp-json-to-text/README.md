# SNMP JSON-to-text converter

Convert a [walkthrough schema-1 JSON](../snmp-walkthrough/output-schema.md) into a sectioned UTF-8 text report for human inspection, troubleshooting or sharing. This independent tool needs Python 3.10+ and the standard library only. It works in the [Terminal & SSH](https://github.com/home-assistant/app-ssh/blob/main/ssh/DOCS.md) environment described in the [walkthrough guide](../snmp-walkthrough/README.md), or another compatible terminal. It requires no Net-SNMP tools, credentials, network access, HA Core access or RackCardStudio installation.

The [structured AI reference](ai-reference.md) provides model-independent command and report specifications.

## Usage

Download this directory, open a terminal in it, and supply the path to a saved JSON file:

```sh
python3 snmp_json_to_text.py /config/snmp-discovery/192_0_2_10_switch1.json
```

The default output is the same path with `.txt` instead of `.json`. The source remains unchanged. Specify `--output` to select another text file, or `--overwrite` to explicitly replace an existing text report. The output must be a separate `.txt` file.

## Select report sections

| `--section` | Contents |
| --- | --- |
| `all` (default) | All report sections |
| `summary` | Status, settings and statistics |
| `identity` | Retrieved system identification |
| `standard` | Standard and other non-private OID values |
| `private` | Private OID values |
| `notifications` | Local trap/notification definitions |
| `mib-catalog` | Local MIB metadata and translated definitions |
| `progress` | All selected objects and saved progress |
| `errors` | Historical errors |
| `outstanding` | Pending, interrupted, failed and other incomplete objects |

```sh
python3 snmp_json_to_text.py /config/snmp-discovery/192_0_2_10_switch1.json \
  --section outstanding --output /config/snmp-discovery/switch1_outstanding.txt
```

The converter separates observations and metadata, retains raw values, access, units, enumerations, timestamps and error history where available, and labels missing metadata as not established. It rejects incompatible schemas and does not query equipment or repair JSON. `--help` lists options.

## Privacy and verification

Conversion is entirely local. No data is uploaded anywhere. Sharing with RackCardStudio GitHub is optional. Review the text and JSON for IPs, MACs, serial numbers, credentials returned by equipment and other sensitive configuration before publishing. The report is for interpretation, not live telemetry. Run the offline converter tests using `python3 -m unittest -v test_snmp_json_to_text.py` from this directory. Licensed under the repository's [GNU GPLv3](../../LICENSE).
