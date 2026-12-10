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

Store literal text, not HTML tags inserted by the application or HTML entities. Render with `textContent` and CSS `white-space: pre-wrap; overflow-wrap: anywhere; text-align: left;` or an equivalent safe text-only mechanism. A user-supplied literal `<b>` remains text. Use a real serializer for YAML/JSON and encode URL values appropriately. Do not build markup, JavaScript or YAML by concatenating untrusted input.

## Shared Python functions

| Function | Purpose |
| --- | --- |
| `load_common_schema()` | Load the packaged common rules |
| `validate_name(value, schema)` | Return canonical NFC name or reject |
| `name_key(value, schema)` | Return casefolded canonical comparison key |
| `validate_unique_name(value, records, name_field, schema, exclude_id=None)` | Validate against custom records in one category; exclude the edited ID if supplied |
| `validate_description(value, schema)` | Return newline-normalized description or reject |
| `validate_json_value(value, path='$')` | Reject non-JSON values, nonfinite numbers, nonstring keys, cycles and invalid Unicode surrogates |
| `decode_json(text)` | Parse JSON and reject duplicate keys and nonstandard numeric constants |
| `validate_value(value, rule, schema, path='value')` | Validate a field and return an isolated validated value |
| `validate_fields(value, rule, schema, path='record')` | Validate an object, apply declared defaults, reject missing or unknown fields |

The storage envelope additionally enforces category-wide uniqueness including reserved built-in names. All validation failures use `ValidationError`, a subclass of `ValueError`.

## Field-rule vocabulary

The common field validator uses a project-specific rule format, not a complete JSON Schema implementation.

| Rule | Meaning |
| --- | --- |
| `type` | `string`, `integer`, `number`, `boolean`, `object`, `array`, `null` |
| `format` | `name`, `description`, `long_description` |
| `enum` | List of permitted exact values and types |
| `minimum`, `maximum` | Inclusive numeric bounds |
| `min_length`, `max_length` | Inclusive string, array or object length |
| `pattern` | Python regular expression, full-string match |
| `properties` | Mapping of field names to field rules |
| `required` | List of required fields, evaluated after defaults |
| `additional_properties` | `false` (default), `true`, or a field rule for additional keys |
| `items` | Rule applied to each array element |
| `default` | Value applied to omitted fields and validated like explicit values |

Boolean values are not integers or numbers. Enumerations distinguish `true` from `1`. Defaults are copied rather than shared between records. Example:

```json
{
  "properties": {
    "name": {"type": "string", "format": "name"},
    "description": {"type": "string", "format": "description", "default": ""},
    "width": {"type": "integer", "minimum": 0, "maximum": 6, "default": 2}
  },
  "required": ["name"]
}
```

Security requires both backend validation and context-appropriate rendering. The application layer must enforce authorization, safely parse YAML, apply component-specific validation and reject incompatible references. Field rules and text restrictions alone do not provide authorization or HTML sanitization.
