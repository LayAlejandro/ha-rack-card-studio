# Common validation

All component categories use the same validation rules. Component-specific schemas define additional fields and restrictions.

## Names

| Rule | Value |
| --- | --- |
| Type | String |
| Length | 3–32 Unicode code points after NFC normalization |
| Case | Uppercase and lowercase accepted |
| Letters | Unicode letters (`L` general category), including accented letters and `ñ` / `Ñ` |
| Digits | ASCII `0`–`9` |
| Spaces | Ordinary internal spaces only (U+0020) |
| Punctuation | `-` `_` `.` `,` `(` `)` `:` `#` `&` |
| Leading/trailing whitespace | Rejected |
| Other punctuation, line breaks, control characters | Rejected |
| Uniqueness | Within the entire category, independent of type; NFC + Unicode casefold |

`José` and `Jose` followed by combining acute accent normalize to the same name. `Example Port 47` and `example port 47` collide. `Patch Panel #2` and `Audio & Video` are valid. Quotation marks, apostrophes, angle brackets, backticks, backslashes and a standalone acute accent are not permitted in names. `Generic RJ45` and `Generic SFP` are reserved Ethernet port names, case-insensitively.

## Multiline descriptions

| Rule | Value |
| --- | --- |
| Type | String |
| Default | Empty string when a component declares this default |
| Length | 0–512 Unicode code points after newline normalization; Unit and Rack descriptions allow 0–2048 |
| Line breaks | LF (U+000A); CRLF and CR normalized to LF |
| Characters | Printable Unicode characters and LF; other nonprintable characters rejected |
| Leading/trailing whitespace | Rejected for nonempty values |
| HTML interpretation | None |

Each LF counts as one character. Internal blank lines and consecutive spaces are preserved. The empty string is valid, but a string containing only spaces or line breaks is not. Unlike names, descriptions are not Unicode-normalized. They retain their literal printable text.

Example input in YAML:

```yaml
description: |-
  Office network #2
  VLAN 10 & 20
  Access Point "East"
```

Equivalent JSON:

```json
{"description":"Office network #2\nVLAN 10 & 20\nAccess Point \"East\""}
```

Descriptions display as plain text, not markup.

Unknown configuration fields, invalid types and values outside declared ranges are rejected. Defaults apply only to omitted fields; explicit null values are accepted only where listed. Booleans are not integers. YAML must contain JSON-compatible values.
