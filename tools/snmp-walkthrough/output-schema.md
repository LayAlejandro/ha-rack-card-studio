# Discovery JSON reference

Schema version: **1**. Walkthrough version: 2.1.1. Schema version and tool version are independent. The file is UTF-8 JSON, named from the canonical IP and user-selected lowercase alphanumeric identifier. Each save replaces the preceding checkpoint atomically; no text report is required. OIDs are numeric strings with a leading period, timestamps are ISO 8601 UTC, and unavailable metadata is `null` rather than inferred.

## Top-level fields

| Field | Type and meaning |
| --- | --- |
| `schema_version` | Integer, currently 1 |
| `tool_version` | String, current writer version |
| `ip`, `identifier` | Strings, canonical IP and user token |
| `created_at`, `updated_at` | UTC timestamps |
| `status`, `reason` | Overall status and explanation; `pending`, `in-progress`, `complete`, `partial`, `limited` or `suspended` |
| `identity` | Map of retrieved standard identity OIDs to value records |
| `settings` | Most recent non-sensitive live configuration and selected profile; credential/config paths and context excluded |
| `standard` | Map of retrieved non-private OIDs to value records |
| `private` | Map of retrieved private OIDs (under `.1.3.6.1.4`) to value records |
| `catalog_status` | Optional most recent local catalog status: `in-progress`, `complete` or `partial` |
| `mib_catalog` | Map of local MIB definition OIDs to metadata records |
| `notifications` | Map of notification definition OIDs to metadata records; not received trap events |
| `progress` | Map of selected object keys (`get:<oid>` or `walk:<oid>`) to progress records |
| `errors` | Array of retained historical error records |
| `statistics` | Cumulative `requests`, `responses`, `runs` (including catalog runs), `elapsed_seconds` (live network runs) |

## Value records

- `oid`: exact returned instance OID.
- `snmp_type`: type label from Net-SNMP output, or null when not established.
- `raw_value`: textual payload, preserved without unit conversion, enumeration mapping or guessed numeric meaning.
- `raw_response`: original numeric OID/value line, including continuations.
- `retrieved_at`: observation timestamp.
- `group`: standard MIB group or private enterprise grouping.
- `object_oid`: longest matching local object definition, or null.
- `instance`: suffix relative to a resolved object OID, or null. The suffix alone does not identify the semantics of a table index.

The maps keep the latest observation of each OID, so overlapping selected branches do not duplicate the value. Identity readings may also be represented in `identity` for convenient access. A reference to a value in a progress record identifies an OID, not a versioned historical snapshot. MIB metadata does not prove that a device exposes the object or that its firmware implements the documented semantics.

## MIB metadata records

Each record contains `oid`, `mib`, `object`, `access`, `syntax`, `units`, `enumerations` (map of name to integer), `description`, `index_definition`, `notification` (boolean) and `definition` (raw translated block). Missing or ambiguous definitions may leave fields null or enumeration maps empty. For actual table-index interpretation consult the parent table/entry definitions, including `INDEX` and `AUGMENTS`. A scalar definition's instance is normally `.0`. Notification metadata is not evidence of an event; no trap listener runs in the walkthrough. MIB cataloging may be incomplete if imports or translation fail.

## Progress records

- `name`, `root`, `description`: selected section label, numeric root and purpose.
- `exact`: true for GET, false for GETNEXT traversal.
- `status`: `pending`, `in-progress`, `completed`, `empty`, `interrupted` or `failed`.
- `cursor`: last committed successful OID, initially the selected root. For a walk, resume uses GETNEXT on this cursor.
- `attempts`: failed attempts since the last explicit reset; the hard recovery limit is three. Completed/empty objects are skipped; failed objects require targeted recovery.
- `oids`: unique in-scope retrieved OIDs for this selected object. Values are looked up in the standard/private maps.
- `started_at`, `finished_at`: timestamps of latest attempt start/end, or null.

`empty` means no in-scope values were returned, not proof of absent hardware. `interrupted` includes operator suspension and execution limits and is eligible for ordinary continuation. An `in-progress` checkpoint after an abrupt process termination is also eligible. A `failed` record retains its partial values and cursor. Resetting failed attempts changes counters only. The outstanding report selects all statuses except `completed` and `empty`.

## Error records

Each entry contains `at` (UTC), `kind` (e.g. `communication`, `object`, `health`, `cpu`, `identity`, `uptime`, `catalog`, `slow-response`), `oid` (numeric OID or null) and `message` (controlled diagnostic). Historical errors remain after successful recovery. Current outstanding objects are identified by progress status, not by deleting past errors. Command stderr is not persisted because diagnostics can contain configuration details.

## Consumption and privacy

Read numeric values, units and enumerations from their respective fields; do not assume a value is numeric simply because it resembles a number. Preserve missing data and timestamps. Use the [converter](../snmp-json-to-text/README.md) for text. No output is uploaded. SNMP-returned data and filenames may identify equipment and networks; inspect and redact before voluntarily sharing. The output is a discovery record, not a sensor configuration or a continuous telemetry stream.
