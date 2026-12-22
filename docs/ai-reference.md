# RackCardStudio — AI functional reference

- Product: RackCardStudio.
- Applicable version: 0.10.0.
- Environment: Home Assistant 2026.12 or later.
- Purpose: Construct and use supported RackCardStudio definitions, dashboard configurations, actions and equipment layouts. RackCardStudio represents equipment and displays Home Assistant entity values.
- Interface boundary: Use only documented actions, fields, types and values. Do not infer an interface from similar products. This reference is independent of AI provider or model.
- Configuration: YAML examples are Home Assistant action or dashboard configuration as indicated. Substitute real local IDs, entities and asset URLs. Names and numeric IDs shown as examples are not pre-existing definitions unless explicitly identified as generic.
- Field specifications: Common fields apply to all types in the category unless a type-specific field overrides them. Required status refers to a full definition after the create action supplies its type. Conditional requirements and effective defaults appear in the associated behavior rules. Registry-managed fields are returned where applicable, not authoring inputs. Lengths are characters for strings and entries for arrays or maps. Numeric bounds are inclusive. Exact regular expressions are full matches. Dimensions and positions use integer CSS pixels unless stated otherwise. For maps with documented keys, do not supply arbitrary other keys; PST properties are permitted only at explicitly supported locations and for supported primary properties.


## Installation

- Requires Home Assistant 2026.12 or later. RackCardStudio is one integration; no separate dashboard plugin, icon integration or translation installation is needed.

### Install and activate

- Marketplace installation:
  - Required user role: Administrator.
  - Location: Settings → Marketplace.
  - Prerequisite: Accept the Marketplace warning if prompted.
  - Catalog entry: RackCardStudio.
  - Sequence:
    1. Search for RackCardStudio and open its catalog entry.
    2. Select Install, review the version and confirm installation.
    3. Restart Home Assistant if requested.
    4. Complete integration setup when it opens, or open Settings → Devices & services → Add integration and select RackCardStudio.
- Integration configuration:
  - Location: Settings → Devices & services.
  - Entry count: One per Home Assistant installation.
  - User inputs: None; confirmation only.
  - Credentials and external account: Not required by RackCardStudio.
  - Duplicate entry: Rejected; the existing entry is retained.
  - Successful setup:
    - Registry actions become available.
    - Dashboard resources are registered as described below.
    - Next step: Settings → Tools → Actions to create definitions; add RackCardStudio cards to a dashboard.
  - Update mechanism:
    - Existing Home Assistant entity states, registry action requests and registry change events.
    - Periodic equipment polling: None.
    - Polling preference:
      - Location: Integration System options.
      - Default on entry creation: Disabled.
      - User changes: Retained across reloads and restarts.
      - Effect of enabling: Does not create a RackCardStudio equipment polling mechanism.
- Manual installation:
  - Copy the supplied `custom_components/rackcardstudio/` folder into `/config/custom_components/`.
  - Restart Home Assistant and complete integration configuration as above.
  - YAML integration setup: Unsupported; do not add `rackcardstudio:` to `configuration.yaml`.

### Dashboard resources

- With storage-managed resources (the default), RackCardStudio automatically registers its versioned JavaScript module, including a matching `v` query parameter. YAML dashboards can also use storage-managed resources. Do not add duplicate module entries.

- If you explicitly set `lovelace.resource_mode: yaml`, add the following single entry to your existing `lovelace.resources` list (merge with your other resources; do not replace them):

```yaml
lovelace:
  resource_mode: yaml
  resources:
    - url: /rackcardstudio/loader.js
      type: module
```

- Reload dashboard resources and refresh the dashboard. The stable loader points to the current versioned module directory. YAML resources are never rewritten by the integration. The integration serves only its shipped frontend assets, not your registry or configuration directory. All modules and catalogs are installed together.

### Updates and removal

- Install available updates under Settings → Updates (or replace the whole integration directory for a manual installation), restart HA, and refresh the browser or Companion App. The versioned resource URL changes on release; YAML-managed installations retain their stable loader URL. The registry remains at `/config/rackcardstudio_registry.json`, outside the integration directory. Back it up with your HA configuration.

- Uninstallation:
  - Remove the integration in Settings → Devices & services.
  - Uninstall the repository from Marketplace and restart HA.
- Removing the config entry deactivates registry actions and removes RackCardStudio's storage-managed dashboard resource; YAML-managed installations must remove the resource entry manually. A restart clears previously registered static routes and loaded browser modules. User equipment definitions are retained. Removing the software does not delete your registry.

### Access and display

- Do not put passwords, API tokens, credentials or other secrets in equipment names, descriptions, table markup, embedded cards, media URLs or other configurations. Such metadata can be visible to authenticated dashboard users; any inclusion is at your own risk. Use HA's permission and secret-management mechanisms instead. Ordinary registry exports are not sanitized; review portable exports before sharing.

- RackCardStudio uses fixed equipment dimensions. The dashboard scrolls horizontally when needed and vertically for tall racks. This also applies in the HA Companion App; no automatic graphic scaling is performed. Embedded custom HA cards still need their own installed resources. See language preferences and registry operations.


## Live data and graphical updates

- Source: Existing Home Assistant entity states and attributes. No source-specific coupling, equipment polling, SNMP, automation triggers, source viewer registration or freshness checks.
- Registry validation: Definition syntax, geometry, reference syntax, supported properties and operands; no requirement for a sensor to exist or report a working, fresh or accurate value.
- Data flow:
  - Equipment or other source → source integration's own events or polling → HA entities → frontend `hass` object → Rack / Unit / Cluster / Panel / ports → graphical properties and popup values.
  - Initial load: Request authorized definition and read current frontend data.
  - HA update: Propagate current `hass` to descendants and update associated display properties and open popups without rewriting definitions.
  - Registry mutation: Subscribed cards request fresh authorized definitions.
  - PST event: Select appearance and re-evaluate current data; `default` restores primary properties.
  - Browser timers: Animate graphical colors; no equipment requests. Reduced motion suppresses animation; detachment cancels timers.
- Reading semantics:
  - Named attribute: Read the exact attribute independently of parent entity state, including `unknown` and `unavailable`.
  - Direct reference: Read state; Ethernet associations, ordinary overrides and popup readers prefer a non-null `value` attribute when present.
  - Missing entity or missing/null attribute: Missing reading; configured fallback applies.
  - Explicit `unknown` or `unavailable` text: A supplied value; can be matched by an explicit string condition. Not coerced to zero.
  - Permission filtering: Remove unauthorized references independently, including nested rules. Missing conditions cannot match; missing percentage sources contribute no value.
  - Source responsibility: Collection, accuracy, freshness, refresh policy and actual hardware state.

## Conditional graphical rules

- Supported locations:
  - Ethernet `zone_overrides.<zone>.rules`: Match overrides the zone's color and animation after predefined and fault logic; no match retains ordinary override.
  - Custom Panel indicator `components[].rules`: Match overrides native indicator color and animation; no match uses exact raw `colors`, then `color`, then `#999999`.
  - Table or custom Table component `bindings.<key>.rules`: Match supplies `data-color` or `data-background` color; no match uses exact raw `colors`, then `fallback_color` (default `#999999`). Does not change text.
- `rules`:
  - Type: Ordered array, optional, default empty, 0–64 entries.
  - Evaluation: First rule whose entire condition list matches; no merging. Read raw state or named attribute without `status_maps` or translation.
  - Rule fields (no others accepted):
    - `conditions`: Required array, 1–16 objects.
      - `entity`: Optional reference, 1–512 characters, same syntax as Ethernet associations. Omission creates an unbound condition.
      - `operator`: Required enum `eq`, `ne`, `number`, `lt`, `lte`, `gt`, `gte`, `between`.
      - `value`: Required only for `eq`, `ne`; string 0–512 characters; prohibited otherwise.
      - `threshold`: Required only for `lt`, `lte`, `gt`, `gte`, `between`; finite number; prohibited otherwise.
      - `upper`: Required only for `between`; finite number at least `threshold`; prohibited otherwise.
      - Match semantics:
        - `eq`, `ne`: Scalar string equality or inequality, case-insensitive and trimmed. Missing/unbound/null never matches either.
        - `number`: Finite numeric value or decimal/scientific numeric string.
        - `lt`, `lte`, `gt`, `gte`: Numeric comparison with `threshold`.
        - `between`: Inclusive range `threshold` through `upper`.
        - Numeric comparisons reject booleans, empty text, objects, arrays, nonnumeric strings and unit suffixes. Use source units for thresholds; `entity_units` does not convert rules.
    - `color`: Required string `#RRGGBB` (six hexadecimal digits).
    - `percentage`: Optional finite number 0–100, default 0; Ethernet and indicator only.
    - `percentage_sources`: Optional array 0–16, default empty; Ethernet and indicator only.
      - Each object has optional `entity` with association syntax; no other fields.
      - Use maximum available finite source number (also accepts `%` suffix); clamp 0–100. If none, use `percentage` or 0.
    - `background`: Optional `#RRGGBB`; Ethernet ordinary zone background fallback; indicator `#303538`.
    - `rate`: Optional integer 2500–10000 milliseconds; Ethernet zone/preset fallback or 2500; indicator 2500.
    - Table restriction: Only `conditions` and `color` accepted.
  - Animation: Positive resolved percentage uses existing blink timing. Ethernet retains configured steps/cycles and alternate color sequence; Panel indicator uses one primary and one background step. Zero is solid. Ethernet `blink_enabled: false` and browser reduced motion suppress animation.
  - PST: Whole rule list can be replaced by `alternate_state_P_S_T_rules` at supported locations. No individual rule, condition or source fields accept alternate keys.
  - Sharing: Portable zone/indicator rules retain operands and colors but remove entity references; Table binding maps are removed. Rebind locally. Permission filtering removes unreadable references without converting absent conditions into matches.
- Examples of generic usage:
  - Powered-on indication: `gte` with `threshold: 0` on a reported uptime number; fallback neutral. Does not establish freshness or independently determine physical power.
  - Low remaining power budget: `lte` with a device-author-selected threshold in the source unit.
  - Activity: `percentage_sources` referencing RX/TX utilization; maximum of available values.

## Identifiers

- Canonical format: `<category_prefix>_<type_prefix>_<number>`.

- Category: `ethernet_ports`
  - Prefix: `epc`
  - Type codes: `rj45`, `sfp`
  - Example: `epc_rj45_1`
- Category: `clusters`
  - Prefix: `cid`
  - Type codes: `swi` (switch), `pp` (patch panel), `con` (console), `custom`
  - Example: `cid_pp_2`
- Category: `panels`
  - Prefix: `panel`
  - Type codes: `table`, `card`, `media`, `custom`
  - Example: `panel_table_1`
- Category: `units`
  - Prefix: `unit`
  - Type codes: `equip`, `shelf`, `blank`, `cable`, `kvm`, `drawer`
  - Example: `unit_equip_1`
- Category: `racks`
  - Prefix: `rack`
  - Type codes: `open`, `bottom`, `both`, `wall`, `wheels`, `feet`
  - Example: `rack_bottom_1`


- IDs contain only ASCII lowercase letters, digits and underscores in the canonical format. No whitespace, accents, leading zeros, negative values or alternative casing is accepted. `epc_rj45_00001` is invalid, not an alias for `epc_rj45_1`. Custom numbers start at `1`; `0` is reserved only for declared generic types. The two Ethernet generic identities are `epc_rj45_0` and `epc_sfp_0`. Built-in generic identities cannot be retyped or stored as custom records.

- Numbers are unique across all types in a category. The Ethernet port counter, for example, advances from `epc_rj45_97` to `epc_sfp_98` even if port 97 is deleted. Each category has its own persistent high-water mark. Ordinary allocation never reuses committed numbers; a failed transaction consumes no committed number. Explicit `restore_backup` can recover an absent original identity without lowering the category counter.

### Type changes

- Changing a type retains its numeric identity, generates the new canonical ID and updates valid registry references atomically. External dashboard YAML and scripts containing the old ID must be updated separately. A type change is rejected when the resulting definition or reference is invalid.


## Common validation

- All component categories use the same validation rules. Component-specific schemas define additional fields and restrictions.

### Names

- Rule: Type
  - Value: String
- Rule: Length
  - Value: 3–32 Unicode code points after NFC normalization
- Rule: Case
  - Value: Uppercase and lowercase accepted
- Rule: Letters
  - Value: Unicode letters (`L` general category), including accented letters and `ñ` / `Ñ`
- Rule: Digits
  - Value: ASCII `0`–`9`
- Rule: Spaces
  - Value: Ordinary internal spaces only (U+0020)
- Rule: Punctuation
  - Value: `-` `_` `.` `,` `(` `)` `:` `#` `&`
- Rule: Leading/trailing whitespace
  - Value: Rejected
- Rule: Other punctuation, line breaks, control characters
  - Value: Rejected
- Rule: Uniqueness
  - Value: Within the entire category, independent of type; NFC + Unicode casefold


- `José` and `Jose` followed by combining acute accent normalize to the same name. `Example Port 47` and `example port 47` collide. `Patch Panel #2` and `Audio & Video` are valid. Quotation marks, apostrophes, angle brackets, backticks, backslashes and a standalone acute accent are not permitted in names. `Generic RJ45` and `Generic SFP` are reserved Ethernet port names, case-insensitively.

### Multiline descriptions

- Rule: Type
  - Value: String
- Rule: Default
  - Value: Empty string when a component declares this default
- Rule: Length
  - Value: 0–512 Unicode code points after newline normalization; Unit and Rack descriptions allow 0–2048
- Rule: Line breaks
  - Value: LF (U+000A); CRLF and CR normalized to LF
- Rule: Characters
  - Value: Printable Unicode characters and LF; other nonprintable characters rejected
- Rule: Leading/trailing whitespace
  - Value: Rejected for nonempty values
- Rule: HTML interpretation
  - Value: None


- Each LF counts as one character. Internal blank lines and consecutive spaces are preserved. The empty string is valid, but a string containing only spaces or line breaks is not. Unlike names, descriptions are not Unicode-normalized. They retain their literal printable text.

- Example input in YAML:

```yaml
description: |-
  Office network #2
  VLAN 10 & 20
  Access Point "East"
```

- Equivalent JSON:

```json
{"description":"Office network #2\nVLAN 10 & 20\nAccess Point \"East\""}
```

- Descriptions display as plain text, not markup.

- Unknown configuration fields, invalid types and values outside declared ranges are rejected. Defaults apply only to omitted fields; explicit null values are accepted only where listed. Booleans are not integers. YAML must contain JSON-compatible values.


## Registry references

- References connect component definitions without duplicating their data. An Ethernet port may be selected by a cluster, a Cluster may be selected by a Unit, a Panel by a Cluster or another Panel, and units may be selected by a rack. The component schemas determine which fields hold references, valid target categories and type codes, and assignment restrictions. A generic port may be repeated; custom Ethernet port assignments must not be repeated within one cluster.

### Reference behavior

- All referenced IDs must exist as custom or allowed built-in definitions.
- A target must match its declared category and type.
- Duplicate custom assignments in a uniqueness group are rejected; generic definitions are exempt.
- Changing a component type changes its canonical ID and rewrites all schema-declared references to the old ID, without altering plain text that happens to contain the same string.
- The final definition set is validated after rewrites, including schema rules for affected records.
- Deletion is blocked if a remaining definition still references the target.
- A failed dependency or compatibility check rejects the entire transaction.
- External YAML and other external references are not rewritten by the registry.

### Bulk import aliases

- A create/import item may have a local `alias`. A reference field may contain the quoted string `"@alias"` to refer to a component allocated in the same batch. All IDs are allocated before aliases are resolved. Only declared reference values are resolved; names and descriptions remain plain text. References are stored as canonical IDs, never alias tokens.

### Unit and Rack placement

- Each Cluster has at most one owning Unit. Its `parent_unit_id` is derived from Unit placement. A Panel has at most one owning Cluster or Panel; cycles are rejected. Each Unit may be installed in at most one Rack. The entire working state is checked for applicable component overlap, matching Cluster U size, Unit bounds, rack occupancy and capacity before commit. Within a Panel or Cluster, declared component and nested Panel rectangles must not overlap unless the containing definition has `css` or `css_file`. Touching edges are allowed. Detaching a child or Unit does not delete it.


## Dimensional standards

- All dimensions are integer CSS pixels at the 96 ppi reference. The dashboard may scroll; native graphic dimensions must never be scaled to make a layout fit. Display zoom and physical monitor density may differ.

### Hierarchy and available area

- Rack → Unit → Cluster → Panel (including nested Panels). Equipment is 1632 px wide and 168 px per U, 1–4U. Rack mounting dimensions remain as specified in rack graphics.

- An Equipment Unit and a Cluster each have an independent `perimeter` boolean (default true). When enabled the combined border and inside/outside padding is 5 px per side (default 1 + 2 + 2); when disabled all three consume zero space. `show_border: false` merely hides the border while retaining its allocation. Panels have no built-in perimeter.

- U: 1
  - Unit height: 168
  - Cluster interior with both perimeters: 148
  - With one perimeter: 158
  - With neither: 168
- U: 2
  - Unit height: 336
  - Cluster interior with both perimeters: 316
  - With one perimeter: 326
  - With neither: 336
- U: 3
  - Unit height: 504
  - Cluster interior with both perimeters: 484
  - With one perimeter: 494
  - With neither: 504
- U: 4
  - Unit height: 672
  - Cluster interior with both perimeters: 652
  - With one perimeter: 662
  - With neither: 672


- The Unit interior width is 1622 px with perimeter, 1632 without. Mounted Clusters occupy the full Unit interior height, and have `vertical_offset: 0`. They must match the parent `unit_size`. A standalone Cluster uses `168U - 10` as its target height. Shelf Units use 1632 × (168U − shelf thickness). Clusters cannot stack vertically or overlap. Each Cluster is at most 1632 px wide, and the Unit validates the combined occupied rectangles against its available interior.

### Native artwork

- Graphic: RJ45 integrated
  - Width × height: 52 × 52
- Graphic: RJ45 status-free
  - Width × height: 52 × 42
- Graphic: SFP integrated
  - Width × height: 62 × 54
- Graphic: SFP status-free
  - Width × height: 62 × 44
- Graphic: USB-A
  - Width × height: 48 × 20
- Graphic: USB Mini-B
  - Width × height: 27 × 13
- Graphic: USB Micro-B
  - Width × height: 27 × 8
- Graphic: USB-C
  - Width × height: 32 × 11
- Graphic: DB9
  - Width × height: 62 × 30
- Graphic: DB9 with screws
  - Width × height: 116 × 30


- The RJ45 and SFP above/below variants have the same footprint. See icons for indicators and other artwork.

### Predefined Cluster layout

- Column width is the maximum native connector width in that column. Row height is the maximum native connector height in that row, plus 10 px for each visible number/description label that is not moved to an information table. Horizontal and vertical spacing are independently configured with `horizontal_padding_between_ports` and `vertical_padding_between_ports` (each 0–4 px, default 2). External information table rows have a 10 px height for number, description and direction, or the selected indicator's native height. An image uses its declared height. Multiple information areas may occupy the same position; gaps between vertical tracks use vertical spacing.

- Content width equals the sum of column widths and horizontal gaps. Content height equals the sum of row heights, information heights and vertical gaps. Add 10 px in each dimension if Cluster perimeter is enabled. Cluster width is the derived occupied width; its allocated height is the full target height, never the content height. Unused vertical space is permitted. Content exceeding the usable height is rejected. Custom Clusters derive width from the positioned Panels instead; mixed layouts include both the predefined grid and Panel bounds.

### Panels and custom CSS

- Panel width and height are derived from the largest right and bottom extents of the declared component rectangles and child Panels. All coordinates are nonnegative integer pixels relative to the interior origin. Graphic and indicator components derive dimensions from the bundled SVG; text, table, media and embedded HA card components declare their allocation. Panels have no U setting or mandatory border. Nested panels have their own local origin. The registry calculates the declared extent before accepting a definition. CSS can change arrangement within these allocations, but must not resize standardized graphics or cause overflow. Explicitly establish occupied rectangles for absolutely positioned elements. See custom CSS and validation.

- Known invalid geometry is rejected atomically. Arbitrary CSS, external images, browser font/layout differences and third-party cards cannot be fully validated in the registry. Verify the result on your own dashboard; there is no continuous geometry validator during normal rendering.


## Registry operations

- RackCardStudio uses one registry for definitions. YAML is an input and export format; no parallel component-definition YAML files are needed. All mutations follow the same rules whether submitted through YAML or a configuration popup.

### Actions in Home Assistant

- The integration domain is `rackcardstudio`. The actions are accessible through **Settings → Tools → Actions**. Administrators can use these actions to manage definitions. A new successful mutation publishes a `rackcardstudio_registry_changed` event with the committed `revision`.

- Activate RackCardStudio through Settings → Devices & services → Add integration after installing it. See installation. The integration stores data at `/config/rackcardstudio_registry.json`. Ordinary registry operations require no restart.

- Action: `rackcardstudio.create`
  - Purpose: Allocate IDs and add definitions
  - Response: Optional
- Action: `rackcardstudio.import`
  - Purpose: Bulk creation; identical semantics to `create`
  - Response: Optional
- Action: `rackcardstudio.update`
  - Purpose: Modify supplied properties of existing definitions
  - Response: Optional
- Action: `rackcardstudio.replace`
  - Purpose: Replace full definitions and apply omitted optional defaults
  - Response: Optional
- Action: `rackcardstudio.delete`
  - Purpose: Delete definitions, subject to dependency checks
  - Response: Optional
- Action: `rackcardstudio.query`
  - Purpose: Read definitions with optional filters
  - Response: Required
- Action: `rackcardstudio.export`
  - Purpose: Export filtered definitions as YAML
  - Response: Required
- Action: `rackcardstudio.export_unit`
  - Purpose: Privacy-filtered portable Unit and dependencies
  - Response: Required
- Action: `rackcardstudio.import_unit`
  - Purpose: Create a complete portable Unit bundle atomically
  - Response: Optional
- Action: `rackcardstudio.backup`
  - Purpose: Full definition backup (optional ID)
  - Response: Required
- Action: `rackcardstudio.restore_backup`
  - Purpose: Restore a full backup with original IDs
  - Response: Optional
- Action: `rackcardstudio.export_component`
  - Purpose: Portable Panel, Cluster or Unit
  - Response: Required
- Action: `rackcardstudio.import_component`
  - Purpose: Import portable definition bundle
  - Response: Optional


- Create and update operations accept the supported categories and type codes. Each component reference defines its own properties, defaults, options and dependencies. The registry does not accept arbitrary undocumented properties.

### Common mutation parameters

- Field: `request_id`
  - Required: Yes
  - Default: None
  - Accepted values: 1–128 ASCII letters (`A–Z`, `a–z`), digits (`0–9`), underscores (`_`) and hyphens (`-`). A fresh UUID or another unique token is suitable.
- Field: `items`
  - Required: One of `items` or `yaml`
  - Default: None
  - Accepted values: List containing 1–1000 operation items, except `restore_backup` (nonempty list within the request-size limit).
- Field: `yaml`
  - Required: One of `items` or `yaml`
  - Default: None
  - Accepted values: Raw YAML text containing the same list of operation items.
- Field: `expected_revision`
  - Required: No
  - Default: Omitted
  - Accepted values: Null or an integer from 0 upward; null or omission disables the revision check. A supplied integer must match the current revision for a new request.


- Maximum serialized request size is 1 MiB. The raw `yaml` input also has a 1 MiB limit. The parser accepts safe YAML values compatible with JSON and rejects duplicate mapping keys, aliases, non-string mapping keys and unsupported tags or nonfinite numbers. The ordinary `items` field accepts data already parsed by Home Assistant; duplicate keys discarded by an upstream parser cannot be recovered. Use raw `yaml` for strict duplicate-key checking.

- Every batch runs atomically. If any item fails, the entire batch fails and no definitions, counters or successful request receipts are committed. New requests advance the registry revision once, even if an update supplies an unchanged value, because the request receipt is committed. Replaying a successful request does not advance the revision.

### Create and import

- Each item has these fields:

- Field: `category`
  - Required: Yes
  - Default: None
  - Accepted values: `ethernet_ports`, `clusters`, `panels`, `units`, `racks`
- Field: `type`
  - Required: Yes, except Units and Racks
  - Default: `equip` for Units, `bottom` for Racks
  - Accepted values: See identifiers for all type codes.
- Field: `record`
  - Required: Yes
  - Default: None
  - Accepted values: Mapping of properties defined by the component schema; exclude the registry-assigned ID.
- Field: `alias`
  - Required: No
  - Default: Omitted
  - Accepted values: Unique token within the batch, 1–64 lowercase ASCII letters, digits and underscores; must start with a lowercase letter.


- The registry assigns IDs. User-supplied identity fields such as `port_id` are rejected in `record`. A type property declared by the component schema must agree with the item's `type`. A repeated name (case-insensitive within the category) is rejected rather than overwritten.

- Example action syntax for creating an Ethernet Port using its component schema:

```yaml
action: rackcardstudio.create
data:
  request_id: create-example-port-01
  items:
    - category: ethernet_ports
      type: rj45
      record:
        port_name: Example Port 01
```

- A bulk `import` uses the same `items` format. The engine first allocates all IDs, then resolves `@alias` references in schema-declared reference fields. This permits a definition to reference another definition created later in the same batch. Alias names are local to the request; only canonical IDs are stored. Quote values beginning with `@` in YAML. Ordinary names, descriptions and sensor values are never treated as aliases.

### Update and replace

- Field: `id`
  - Required: Yes
  - Default: None
  - Accepted values: Existing canonical custom component ID.
- Field: `type`
  - Required: No
  - Default: Existing type
  - Accepted values: An allowed type within the same category.
- Field: `record`
  - Required: Yes
  - Default: None
  - Accepted values: Component properties, excluding the ID field.
- Field: `confirm_destructive`
  - Required: No
  - Default: `false`
  - Accepted values: `true`, `false`; `true` is accepted for cluster structural changes and panel, Unit and Rack type changes or component/placement removals requiring explicit confirmation.


- `update` preserves omitted top-level properties. A supplied mapping or list replaces that whole property's value; include every entry you intend to retain in that property. `replace` applies the supplied definition and schema defaults to omitted optional fields. Required properties must be supplied for replacement.

```yaml
action: rackcardstudio.update
data:
  request_id: rename-example-port-01
  items:
    - id: epc_rj45_1
      record:
        port_name: Example Router Port
```

```yaml
action: rackcardstudio.replace
data:
  request_id: replace-example-port-01
  items:
    - id: epc_rj45_1
      record:
        port_name: Example Router Port
```

- IDs above are examples; use IDs returned by the registry. A type change retains the numeric identity, reconstructs the full ID and updates all schema-declared references atomically. Incompatible definitions or references cause rejection. For clusters, a confirmed structural `update` removes incompatible inherited port data and deleted positions automatically when `ports` is omitted. A full `replace` applies the supplied definition. See Cluster Card. For panels, changing type requires explicit replacement components; removing components or changing type requires confirmation. See Panel Cards. External dashboard YAML references must be updated separately.

### Delete

- Each item contains only `id`, an existing custom component ID. Built-in generic components cannot be deleted, updated or replaced. Deleting a referenced component is rejected if a reference remains at the end of the batch. Multiple related definitions can be deleted together; no automatic cascade is performed. Ordinary allocation never reuses deleted committed numbers; explicit `restore_backup` can recover an absent original identity.

```yaml
action: rackcardstudio.delete
data:
  request_id: delete-example-port-01
  items:
    - id: epc_rj45_1
```

### Duplicate requests and responses

- Use a unique `request_id` for each new mutation. A retry must use the same token and identical operation, items and expected revision. A repeated identical request returns the original IDs and committed revision with `replayed: true`. Reusing a token with different input is rejected. Request receipts are retained permanently, including after deletion, so an old retry cannot recreate a deleted component.

- Example response:

```yaml
revision: 1
results:
  - id: epc_rj45_1
replayed: false
```

- A type change may also return `previous_id`. A creation with an alias returns `alias`. A deletion returns `deleted: true`. The revision in a replay is the original commit revision; query again for the latest snapshot. A failed request does not create a success receipt. If the storage layer reports a failure after publication, query or retry using the same token before submitting another mutation.

### Portable Unit sharing

- `export_unit` accepts a Unit `id` and returns privacy-filtered YAML with its dependency bundle. `import_unit` accepts `request_id`, either `yaml` or `items`, and optional `expected_revision`. It requires exactly one Unit with a closed dependency set and allocates new local IDs, making names unique as necessary. See portable equipment definitions for examples, privacy rules and community review.


### Category and type filters

- `category`: `ethernet_ports`
  - `type` values: `rj45`, `sfp`
- `category`: `clusters`
  - `type` values: `swi`, `pp`, `con`, `custom`
- `category`: `panels`
  - `type` values: `table`, `card`, `media`, `custom`
- `category`: `units`
  - `type` values: `equip`, `shelf`, `blank`, `cable`, `kvm`, `drawer`
- `category`: `racks`
  - `type` values: `open`, `bottom`, `both`, `wall`, `wheels`, `feet`


- A type filter requires a category. All listed categories have type codes.

### Query and export actions

- Field: `category`
  - Required: No
  - Query default: All
  - Export default: All
  - Accepted values: Category from the table above.
- Field: `type`
  - Required: No
  - Query default: All
  - Export default: All
  - Accepted values: Type belonging to the selected category; requires `category`.
- Field: `id`
  - Required: No
  - Query default: All
  - Export default: All
  - Accepted values: One canonical component ID; must agree with other supplied filters.
- Field: `include_generic`
  - Required: No
  - Query default: `true`
  - Export default: `false`
  - Accepted values: `true`, `false`


- Example: return the available RJ45 Ethernet Port Definitions.

```yaml
action: rackcardstudio.query
data:
  category: ethernet_ports
  type: rj45
```

- Example: obtain one built-in definition.

```yaml
action: rackcardstudio.query
data:
  id: epc_sfp_0
```

- Example: export the Ethernet Port Definitions as YAML.

```yaml
action: rackcardstudio.export
data:
  category: ethernet_ports
```

- The query response contains `revision` and `components`, a mapping from category to a list of matching definitions. Matching records are sorted by numeric identity and then ID. An unknown ID or conflicting filter is rejected; a valid category/type with no matching definitions returns an empty list. Returned values are isolated snapshots, not writable references into the registry.

- The export response contains `revision` and `yaml`. The YAML string contains the same filtered component snapshot, including assigned IDs. It is useful for documenting, sharing and generating subsequent create, update or replace requests. It is not a raw registry backup and is not directly a create request: counters and request receipts are not included. For creation, remove assigned ID properties and use the create/import item structure; for updating or replacing, supply existing IDs as item `id` values. Use `rackcardstudio.backup` for a definition backup that supports restoration.

### Built-in generic definitions

- `port_id`: `epc_rj45_0`
  - `port_name`: Generic RJ45
  - `port_type`: `rj45`
- `port_id`: `epc_sfp_0`
  - `port_name`: Generic SFP
  - `port_type`: `sfp`


- These records are provided by the catalog, not stored as custom components, and cannot be modified or deleted. The generic names are reserved in their category.

### Permissions and display updates

- Full registry queries, exports and mutations require a Home Assistant administrator. Authenticated users can display individual Rack, Unit, Cluster and Panel Cards. Configured display metadata is not private per user; entity bindings and readings respect Home Assistant permissions. Embedded Home Assistant cards use the viewing user's Home Assistant context. A successful new mutation updates subscribed cards without a restart. A repeated identical request does not publish another change event.


## Ethernet Port Definitions

- An Ethernet Port Definition identifies an active RJ45 or SFP hardware port and associates it with Home Assistant entities. Definitions are stored in the RackCardStudio registry, independently of the clusters that display them. A Cluster Card owns its graphical positions, numbering, orientation, descriptions, placement and interactions. A port definition does not require a separate dashboard card or a permanent YAML file.

### Configuration parameters

- All parameter names and enumerated values are case-sensitive.

- Parameter: `port_id`
  - Required: Generated
  - Default: Next committed Ethernet Port identity
  - Accepted values / range: `epc_rj45_N` or `epc_sfp_N`, where `N` is a positive integer without leading zeros. `0` is reserved for built-ins. Do not include this field in a create, update or replace record.
- Parameter: `port_name`
  - Required: Yes
  - Default: None
  - Accepted values / range: 3–32 characters; shared name rules and case-insensitive uniqueness within `ethernet_ports`.
- Parameter: `port_type`
  - Required: Yes, in stored definition
  - Default: Set from the action item's `type`
  - Accepted values / range: `rj45`, `sfp`. If explicitly included in `record`, it must match `type`.
- Parameter: `jack_mode`
  - Required: No
  - Default: `default`
  - Accepted values / range: `default`, `flow`. Controls the jack background, not the jack outline.
- Parameter: `alternate_mode`
  - Required: No
  - Default: RJ45: `poe`; SFP: `optical`
  - Accepted values / range: `default`, `flow`, `poe`, `optical` for either port type.
- Parameter: `entities`
  - Required: No
  - Default: `{}`
  - Accepted values / range: Mapping of the 100 exact association keys to entity references. All associations are optional; omit unconfigured fields.
- Parameter: `default_colors`
  - Required: No
  - Default: `{}`
  - Accepted values / range: Mapping of any of the nine zone names to six-digit RGB hex strings, with or without `#`.
- Parameter: `blink_enabled`
  - Required: No
  - Default: `true`
  - Accepted values / range: `true`, `false`. Controls animation for all zones.
- Parameter: `blink_timing`
  - Required: No
  - Default: `{}`
  - Accepted values / range: Mapping of zone names to timing settings. See timing.
- Parameter: `zone_overrides`
  - Required: No
  - Default: `{}`
  - Accepted values / range: Mapping of zone names to fixed or entity-driven colors and blinking settings. See overrides.
- Parameter: `entity_units`
  - Required: No
  - Effective default: Empty mapping
  - Accepted keys: Same standardized association roles as `entities`.
  - Values: Nonempty unit strings, maximum 32 characters, no ASCII control characters. For `speed`, `configured_speed`, `rx_speed`, `tx_speed`: `bps`, `kbps`, `Mbps`, `Gbps`, `Tbps`, `Pbps`, `Ebps`, `Zbps`, `Ybps` only.
  - Priority: Explicit unit, then value suffix, then direct entity unit metadata. Does not alter source state or raw rule thresholds.
- Parameter: `status_maps`
  - Required: No
  - Default: `{}`
  - Accepted values / range: Mapping of association keys to mappings of raw state text to replacement state text. Replacement strings: 0–512 characters. Matching ignores surrounding whitespace and case; first matching entry wins.
- Parameter: `fault_rules`
  - Required: No
  - Default: `[]`
  - Accepted values / range: Ordered list of entity-driven fault rules. See below.
- Parameter: `pill_labels`
  - Required: No
  - Default: `{}`
  - Accepted values / range: Optional independent label sources for `top`, `bottom`, `number`. See pill labels.


- Names, IDs, transaction limits and component operations use shared validation, identifiers and registry operations. Unrecognized parameters and association keys are rejected. Port descriptions belong to the cluster, not to Ethernet Port Definitions.

### Built-in definitions

- `port_id`: `epc_rj45_0`
  - `port_name`: Generic RJ45
  - `port_type`: `rj45`
- `port_id`: `epc_sfp_0`
  - `port_name`: Generic SFP
  - `port_type`: `sfp`


- The two built-ins are read-only definitions and have no sensor associations or custom behavior. Their names and IDs are reserved. A compatible generic definition can be reused at any position. Active generic positions use the standard active renderer with no bound readings. Passive patch panel and console connectors use their own connector definitions, not Ethernet Port Definitions.

### Create and query

- Enable the integration following installation. Open **Settings → Tools → Actions**, use the YAML input, and run:

```yaml
action: rackcardstudio.create
data:
  request_id: create-example-port-01
  items:
    - category: ethernet_ports
      type: rj45
      record:
        port_name: Example RJ45 Port
```

- The response supplies the assigned ID. Use a different request token for a new operation; retry the identical request with its original token. The registry rejects duplicate names. Ordinary creation does not reuse committed numeric IDs after deletion; explicit backup restoration can recover an absent original ID.

```yaml
action: rackcardstudio.query
data:
  category: ethernet_ports
  type: rj45
```

- The type filter accepts `rj45` or `sfp`. Omit it to query both. The response contains a registry revision and the compatible definitions, including the generic port unless `include_generic: false` is supplied.

- Use `rackcardstudio.update` with the existing ID to replace supplied top-level properties, `rackcardstudio.replace` to replace a complete definition, and `rackcardstudio.delete` to remove an unreferenced definition. `rackcardstudio.import` creates multiple definitions atomically; `rackcardstudio.export` returns YAML. See the complete operation syntax and catalog.

- A type change retains the numeric identity and reconstructs the ID. In an update, omitted properties retain their existing values, including any mode; a replace applies the new type's defaults to omitted optional properties. A conflicting stored reference causes the entire operation to be rejected.

### Associations and custom behavior

- Each entry in `entities` refers to a user's actual HA entity or attribute. Entity bindings may come from any integration. The predefined graphics model interprets normalized values; `status_maps` can translate provider-specific values without changing the raw values displayed in the information popup. For example, map a provider's `up` state to `connected` under `status`, or `on` to `enabled` under `admin_status`.

- All nine color zones can be overridden regardless of the preset modes. A zone can use a static RGB hex value or a reading from an arbitrary entity and can blink using a static or entity-supplied percentage. The graphics reference lists every option and explains precedence and fallbacks.

#### Fault rules

- Each item in `fault_rules` is a mapping:

- Field: `entity`
  - Required: Yes
  - Default: None
  - Accepted values: Entity or attribute reference, as defined in the association reference.
- Field: `values`
  - Required: Yes
  - Default: None
  - Accepted values: Nonempty list of strings, each 0–512 characters; compare normalized state text. Quote YAML values that would otherwise be parsed as numbers or booleans.
- Field: `name`
  - Required: No
  - Default: Entity reference
  - Accepted values: Plain text, 0–512 characters, shared description rules.
- Field: `zone`
  - Required: No
  - Default: Omitted
  - Accepted values: Any of the nine zone names. A matching rule sets that zone to solid red in the predefined model.


- Matching rules add a model fault message. Explicit `zone_overrides` are applied after the predefined model, so a user-defined color or animation can supersede a preset indication, including a fault color. These settings affect visualization, not hardware commands.

### Information popups

- Information popups use configured associations only. Missing entities or missing/null attributes display unavailable; an explicit unknown/unavailable reading is shown as such. Named attributes are independent of parent state. Unconfigured fields are omitted. Names, values and labels are rendered as text.

### Examples

- Ethernet Port actions and static zone overrides
- Generic switch ports 47 and 48
- Shared registry actions


### Exact record field specifications

#### Common record properties

- `port_name`
  - Type: string
  - Required: Yes
  - Format: `"name"`
- `jack_mode`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"default"`
  - Accepted values: `"default"`, `"flow"`
- `entities`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
  - Fields:
    - `acceptable_frames`, `admin_status`, `alias`, `cable_a_distance`, `cable_a_status`, `cable_b_distance`, `cable_b_status`, `cable_c_distance`, `cable_c_status`, `cable_d_distance`, `cable_d_status`, `cable_distance`, `cable_status`, `configured_speed`, `dldp_protocol`, `duplex`, `eee`, `faults`, `flow_control`, `health`, `igmp_snooping`, `ingress_filtering`, `lacp_priority`, `lacp_status`, `lag_membership`, `lag_type`, `last_connection_change`, `loopback_state`, `mac_address`, `mld_snooping`, `mtu`, `optical_bias_current`, `optical_bias_current_alarm`, `optical_bias_current_high_alarm`, `optical_bias_current_high_warning`, `optical_bias_current_low_alarm`, `optical_bias_current_low_warning`, `optical_loss_signal`, `optical_module_status`, `optical_rx_power`, `optical_rx_power_alarm`, `optical_rx_power_high_alarm`, `optical_rx_power_high_warning`, `optical_rx_power_low_alarm`, `optical_rx_power_low_warning`, `optical_temperature`, `optical_temperature_alarm`, `optical_temperature_high_alarm`, `optical_temperature_high_warning`, `optical_temperature_low_alarm`, `optical_temperature_low_warning`, `optical_tx_fault`, `optical_tx_power`, `optical_tx_power_alarm`, `optical_tx_power_high_alarm`, `optical_tx_power_high_warning`, `optical_tx_power_low_alarm`, `optical_tx_power_low_warning`, `optical_voltage`, `optical_voltage_alarm`, `optical_voltage_high_alarm`, `optical_voltage_high_warning`, `optical_voltage_low_alarm`, `optical_voltage_low_warning`, `poe_blink_percentage`, `poe_capacity`, `poe_class`, `poe_current`, `poe_enabled`, `poe_faults`, `poe_limit`, `poe_power`, `poe_priority`, `poe_standard`, `poe_status`, `poe_voltage`, `port_isolation`, `primary_vlan`, `private_vlan_role`, `pvid`, `rx_bytes`, `rx_discards`, `rx_errors`, `rx_speed`, `rx_total_packets`, `rx_utilization_calculated`, `secondary_vlans`, `speed`, `status`, `stp_role`, `stp_state`, `tagged_vlans`, `tx_bytes`, `tx_discards`, `tx_errors`, `tx_speed`, `tx_total_packets`, `tx_utilization_calculated`, `untagged_vlans`, `vlan_priority`
      - Type: string
      - Required: No; conditional rules may apply
      - Maximum length: 512
      - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
- `default_colors`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
  - Fields:
    - `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status`
      - Type: string
      - Required: No; conditional rules may apply
      - Full-match pattern: `"#?[0-9a-fA-F]{6}"`
- `blink_enabled`
  - Type: boolean
  - Required: No; conditional rules may apply
  - Default: `true`
- `blink_timing`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
  - Fields:
    - `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status`
      - Type: object
      - Required: No; conditional rules may apply
      - Other keys: Rejected
      - Fields:
        - `alternate_color`
          - Type: string
          - Required: No; conditional rules may apply
          - Full-match pattern: `"#?[0-9a-fA-F]{6}"`
        - `alternate_cycles`, `alternate_steps`
          - Type: integer
          - Required: No; conditional rules may apply
          - Minimum: 0
          - Maximum: 5
        - `cycles`, `steps`
          - Type: integer
          - Required: No; conditional rules may apply
          - Minimum: 1
          - Maximum: 5
        - `rate`
          - Type: integer
          - Required: No; conditional rules may apply
          - Minimum: 2500
          - Maximum: 10000
- `entity_units`
  - Type: object
  - Required: No
  - Keys and values: See Ethernet `entity_units` parameter above; no arbitrary roles.
- `zone_overrides`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
  - Fields:
    - `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status`
      - Type: object
      - Required: No; conditional rules may apply
      - Other keys: Rejected
      - Fields:
        - `rules`: Optional conditional graphical rule list; see full specification above.
        - `alternate_color`, `background`, `color`
          - Type: string
          - Required: No; conditional rules may apply
          - Full-match pattern: `"#?[0-9a-fA-F]{6}"`
        - `alternate_color_entity`, `background_entity`, `color_entity`, `percentage_entity`
          - Type: string
          - Required: No; conditional rules may apply
          - Maximum length: 512
          - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
        - `alternate_cycles`, `alternate_steps`
          - Type: integer
          - Required: No; conditional rules may apply
          - Minimum: 0
          - Maximum: 5
        - `cycles`, `steps`
          - Type: integer
          - Required: No; conditional rules may apply
          - Minimum: 1
          - Maximum: 5
        - `percentage`
          - Type: number
          - Required: No; conditional rules may apply
          - Minimum: 0
          - Maximum: 100
        - `rate`
          - Type: integer
          - Required: No; conditional rules may apply
          - Minimum: 2500
          - Maximum: 10000
- `status_maps`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
  - Fields:
    - `acceptable_frames`, `admin_status`, `alias`, `cable_a_distance`, `cable_a_status`, `cable_b_distance`, `cable_b_status`, `cable_c_distance`, `cable_c_status`, `cable_d_distance`, `cable_d_status`, `cable_distance`, `cable_status`, `configured_speed`, `dldp_protocol`, `duplex`, `eee`, `faults`, `flow_control`, `health`, `igmp_snooping`, `ingress_filtering`, `lacp_priority`, `lacp_status`, `lag_membership`, `lag_type`, `last_connection_change`, `loopback_state`, `mac_address`, `mld_snooping`, `mtu`, `optical_bias_current`, `optical_bias_current_alarm`, `optical_bias_current_high_alarm`, `optical_bias_current_high_warning`, `optical_bias_current_low_alarm`, `optical_bias_current_low_warning`, `optical_loss_signal`, `optical_module_status`, `optical_rx_power`, `optical_rx_power_alarm`, `optical_rx_power_high_alarm`, `optical_rx_power_high_warning`, `optical_rx_power_low_alarm`, `optical_rx_power_low_warning`, `optical_temperature`, `optical_temperature_alarm`, `optical_temperature_high_alarm`, `optical_temperature_high_warning`, `optical_temperature_low_alarm`, `optical_temperature_low_warning`, `optical_tx_fault`, `optical_tx_power`, `optical_tx_power_alarm`, `optical_tx_power_high_alarm`, `optical_tx_power_high_warning`, `optical_tx_power_low_alarm`, `optical_tx_power_low_warning`, `optical_voltage`, `optical_voltage_alarm`, `optical_voltage_high_alarm`, `optical_voltage_high_warning`, `optical_voltage_low_alarm`, `optical_voltage_low_warning`, `poe_blink_percentage`, `poe_capacity`, `poe_class`, `poe_current`, `poe_enabled`, `poe_faults`, `poe_limit`, `poe_power`, `poe_priority`, `poe_standard`, `poe_status`, `poe_voltage`, `port_isolation`, `primary_vlan`, `private_vlan_role`, `pvid`, `rx_bytes`, `rx_discards`, `rx_errors`, `rx_speed`, `rx_total_packets`, `rx_utilization_calculated`, `secondary_vlans`, `speed`, `status`, `stp_role`, `stp_state`, `tagged_vlans`, `tx_bytes`, `tx_discards`, `tx_errors`, `tx_speed`, `tx_total_packets`, `tx_utilization_calculated`, `untagged_vlans`, `vlan_priority`
      - Type: object
      - Required: No; conditional rules may apply
      - Other keys: Allowed, with the value specification below
      - Additional mapping value:
        - Type: string
        - Maximum length: 512
- `fault_rules`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `entity`
        - Type: string
        - Required: Yes
        - Maximum length: 512
        - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
      - `name`
        - Type: string
        - Required: No; conditional rules may apply
        - Format: `"description"`
      - `values`
        - Type: array
        - Required: Yes
        - Minimum length: 1
        - Array item:
          - Type: string
          - Maximum length: 512
      - `zone`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"outer-outline"`, `"jack-outline"`, `"port-bg"`, `"jack-bg"`, `"alternate-status"`, `"link-status"`, `"trunk-status"`, `"pill-bg"`, `"pill-text"`
- `pill_labels`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
  - Fields:
    - `bottom`, `top`
      - Type: object
      - Required: No; conditional rules may apply
      - Other keys: Rejected
      - Fields:
        - `entity`
          - Type: string
          - Required: No; conditional rules may apply
          - Maximum length: 512
          - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
        - `text`
          - Type: string
          - Required: No; conditional rules may apply
          - Maximum length: 1
          - Format: `"description"`
    - `number`
      - Type: object
      - Required: No; conditional rules may apply
      - Other keys: Rejected
      - Fields:
        - `entity`
          - Type: string
          - Required: No; conditional rules may apply
          - Maximum length: 512
          - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
        - `text`
          - Type: string
          - Required: No; conditional rules may apply
          - Maximum length: 2
          - Format: `"description"`

#### Type `rj45`

- `alternate_mode`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"poe"`
  - Accepted values: `"default"`, `"flow"`, `"poe"`, `"optical"`
- `port_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"rj45"`
  - Location: Selected by the create item type; record type, if supplied, must agree

#### Type `sfp`

- `alternate_mode`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"optical"`
  - Accepted values: `"default"`, `"flow"`, `"poe"`, `"optical"`
- `port_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"sfp"`
  - Location: Selected by the create item type; record type, if supplied, must agree


## Ethernet Port sensor associations

- `entities` is a mapping of optional, case-sensitive RackCardStudio association keys to actual Home Assistant entity references. Every key defaults to omitted; there is no requirement to configure sensors your hardware does not provide. The same association catalog is available for `rj45` and `sfp`. PoE, cable diagnostics and optical groups are commonly used with the corresponding hardware, but associations are not restricted to a manufacturer or a medium.

### Binding syntax

- Each binding is a nonempty string, at most 512 characters, matching `domain.object_id` or `domain.object_id:attribute`. Domain starts with a lowercase ASCII letter; domain and object ID use lowercase ASCII letters, digits and underscores. The optional attribute is nonempty and may not contain a colon or ASCII control character. An attribute reference reads that exact attribute; without an attribute, an entity’s `value` attribute takes precedence when present, otherwise its state is read. Named attributes are read independently of parent state. Missing entities or missing/null attributes use unavailable. Explicit unknown/unavailable text remains a supplied value. Unit priority is explicit `entity_units` entry, value suffix, then direct entity unit metadata; bare speed defaults to Mbps. Do not use an empty binding to disable a field: omit its key.

- Configured readings appear in the information popup. Unconfigured rows are omitted. The display preserves source text and normalizes recognized numeric, speed and data values; arrays are displayed as comma-separated values. The color model normalizes interpreted state text for comparison (case-insensitive). `status_maps` optionally maps vendor values to those expected by the model without modifying the source entity. A role’s status map is retained if any primary or alternate entity for that role is readable. The units listed below describe the conventional reading, not an additional restriction on HA entity IDs.

### Association reference

#### General

- Association: `alias`
  - Display label: Description/Alias
  - Typical unit: —
  - Interpretation: Provider-reported alias text, distinct from the cluster description.
- Association: `admin_status`
  - Display label: Administrative Status
  - Typical unit: —
  - Interpretation: Normalized `enabled`, `disabled`, `warning`, `fault`, `error`, `hardware fault`; other values use the unknown color.
- Association: `health`
  - Display label: Overall Health
  - Typical unit: —
  - Interpretation: `unknown`, `disabled`, `idle`, `healthy`, `warning`, `fault`.
- Association: `status`
  - Display label: Connection Status
  - Typical unit: —
  - Interpretation: `connected`, `disconnected`, `not present`, `lower layer down`, `dormant`; other reported states may display as unknown in the color model.
- Association: `speed`
  - Display label: Negotiated Speed
  - Typical unit: bps, kbps, Mbps, Gbps, Tbps; bare number treated as Mbps by the speed-color model
  - Interpretation: Reported negotiated speed.
- Association: `configured_speed`
  - Display label: Configured Speed
  - Typical unit: —
  - Interpretation: Reported configured speed.
- Association: `duplex`
  - Display label: Configured Duplex
  - Typical unit: —
  - Interpretation: Reported configured duplex.
- Association: `cable_status`
  - Display label: Cable Status
  - Typical unit: —
  - Interpretation: Reported cable status.
- Association: `faults`
  - Display label: Faults
  - Typical unit: —
  - Interpretation: Reported fault array (strings) or text; array supplies structured model faults.


#### VLANs

- Association: `pvid`
  - Display label: Default VLAN
  - Typical unit: —
  - Interpretation: VLAN ID; matches the parent unit VLAN definitions.
- Association: `tagged_vlans`
  - Display label: Tagged VLANs
  - Typical unit: —
  - Interpretation: Array of reported IDs or text containing numeric VLAN IDs; drives the tagged marker.
- Association: `untagged_vlans`
  - Display label: Untagged VLANs
  - Typical unit: —
  - Interpretation: Reported untagged VLAN IDs.
- Association: `acceptable_frames`
  - Display label: Acceptable Frames
  - Typical unit: —
  - Interpretation: Reported acceptable frames.
- Association: `ingress_filtering`
  - Display label: Ingress Filtering
  - Typical unit: —
  - Interpretation: Reported ingress filtering.
- Association: `vlan_priority`
  - Display label: VLAN Priority
  - Typical unit: —
  - Interpretation: Reported vlan priority.
- Association: `private_vlan_role`
  - Display label: Private VLAN Role
  - Typical unit: —
  - Interpretation: Reported private vlan role.
- Association: `primary_vlan`
  - Display label: Primary VLAN
  - Typical unit: —
  - Interpretation: Reported primary vlan.
- Association: `secondary_vlans`
  - Display label: Secondary VLANs
  - Typical unit: —
  - Interpretation: Reported secondary vlans.


#### PoE

- Association: `poe_enabled`
  - Display label: PoE Enabled
  - Typical unit: —
  - Interpretation: Normalized `disabled` disables PoE indication.
- Association: `poe_class`
  - Display label: PoE Class
  - Typical unit: —
  - Interpretation: Reported class `0` through `8`; determines delivering PoE color.
- Association: `poe_status`
  - Display label: PoE Power Status
  - Typical unit: —
  - Interpretation: `on`, `off`, `turning on`, or reported fault text.
- Association: `poe_limit`
  - Display label: PoE Limit
  - Typical unit: W
  - Interpretation: Reported positive limit in watts; combined with capacity for percentage reference.
- Association: `poe_priority`
  - Display label: PoE Priority
  - Typical unit: —
  - Interpretation: Reported poe priority.
- Association: `poe_power`
  - Display label: PoE Power
  - Typical unit: W
  - Interpretation: Reported poe power.
- Association: `poe_current`
  - Display label: PoE Current
  - Typical unit: mA
  - Interpretation: Reported poe current.
- Association: `poe_voltage`
  - Display label: PoE Voltage
  - Typical unit: V
  - Interpretation: Reported poe voltage.
- Association: `poe_faults`
  - Display label: PoE Faults
  - Typical unit: —
  - Interpretation: Reported poe faults.
- Association: `poe_blink_percentage`
  - Display label: PoE Blink Percentage
  - Typical unit: %
  - Interpretation: Explicit utilization percentage; takes precedence over derived percentage.
- Association: `poe_capacity`
  - Display label: PoE Capacity
  - Typical unit: W
  - Interpretation: Reported positive PSE capacity in watts.
- Association: `poe_standard`
  - Display label: PoE Standard
  - Typical unit: —
  - Interpretation: `af`, `at`, `bt3`, `bt4`, `802.3af`, `802.3at`, `802.3bt type 3`, `802.3bt type 4` supply fallback capacity.


#### Traffic

- Association: `rx_speed`
  - Display label: RX Speed
  - Typical unit: bps through Ybps
  - Interpretation: Reported rx speed.
- Association: `tx_speed`
  - Display label: TX Speed
  - Typical unit: bps through Ybps
  - Interpretation: Reported tx speed.
- Association: `rx_utilization_calculated`
  - Display label: RX Utilization
  - Typical unit: %
  - Interpretation: RX utilization, numeric percentage; higher of RX and TX controls activity.
- Association: `tx_utilization_calculated`
  - Display label: TX Utilization
  - Typical unit: %
  - Interpretation: TX utilization, numeric percentage; higher of RX and TX controls activity.


#### Statistics

- Association: `rx_bytes`
  - Display label: RX Total Data
  - Typical unit: B
  - Interpretation: Reported rx total data.
- Association: `tx_bytes`
  - Display label: TX Total Data
  - Typical unit: B
  - Interpretation: Reported tx total data.
- Association: `rx_total_packets`
  - Display label: RX Total Packets
  - Typical unit: packets
  - Interpretation: Reported rx total packets.
- Association: `tx_total_packets`
  - Display label: TX Total Packets
  - Typical unit: packets
  - Interpretation: Reported tx total packets.
- Association: `rx_errors`
  - Display label: RX Errors
  - Typical unit: count
  - Interpretation: Reported rx errors.
- Association: `tx_errors`
  - Display label: TX Errors
  - Typical unit: count
  - Interpretation: Reported tx errors.
- Association: `rx_discards`
  - Display label: RX Discards
  - Typical unit: count
  - Interpretation: Reported rx discards.
- Association: `tx_discards`
  - Display label: TX Discards
  - Typical unit: count
  - Interpretation: Reported tx discards.


#### Advanced

- Association: `mac_address`
  - Display label: MAC Address
  - Typical unit: —
  - Interpretation: Reported mac address.
- Association: `mtu`
  - Display label: MTU
  - Typical unit: B
  - Interpretation: Reported mtu.
- Association: `flow_control`
  - Display label: Flow Control
  - Typical unit: —
  - Interpretation: `enabled`, `disabled`; other values use the unknown color.
- Association: `last_connection_change`
  - Display label: Last Connection Change
  - Typical unit: s
  - Interpretation: Reported last connection change.
- Association: `port_isolation`
  - Display label: Port Isolation
  - Typical unit: —
  - Interpretation: Reported port isolation.
- Association: `eee`
  - Display label: Energy Efficiency (EEE)
  - Typical unit: —
  - Interpretation: Reported energy efficiency (eee).
- Association: `igmp_snooping`
  - Display label: IGMP Snooping
  - Typical unit: —
  - Interpretation: Reported igmp snooping.
- Association: `mld_snooping`
  - Display label: MLD Snooping
  - Typical unit: —
  - Interpretation: Reported mld snooping.
- Association: `loopback_state`
  - Display label: Loopback Detection
  - Typical unit: —
  - Interpretation: Reported loopback detection.
- Association: `dldp_protocol`
  - Display label: DLDP Status
  - Typical unit: —
  - Interpretation: Reported dldp status.
- Association: `stp_state`
  - Display label: STP State
  - Typical unit: —
  - Interpretation: Reported stp state.
- Association: `stp_role`
  - Display label: STP Role
  - Typical unit: —
  - Interpretation: Reported stp role.
- Association: `lag_membership`
  - Display label: LAG
  - Typical unit: —
  - Interpretation: Positive one- or two-digit group number, optionally prefixed with `LAG`; model also accepts no membership.
- Association: `lag_type`
  - Display label: LAG Type
  - Typical unit: —
  - Interpretation: `static`, `dynamic`, `lacp` determine the LAG pill.
- Association: `lacp_priority`
  - Display label: LACP Priority
  - Typical unit: —
  - Interpretation: Reported lacp priority.
- Association: `cable_distance`
  - Display label: Cable Distance
  - Typical unit: provider text or distance
  - Interpretation: Reported cable distance.
- Association: `lacp_status`
  - Display label: LACP Status
  - Typical unit: —
  - Interpretation: Reported lacp status.
- Association: `cable_a_distance`
  - Display label: Cable A Distance
  - Typical unit: distance; use source unit
  - Interpretation: Reported cable a distance.
- Association: `cable_a_status`
  - Display label: Cable A Status
  - Typical unit: —
  - Interpretation: Reported cable a status.
- Association: `cable_b_distance`
  - Display label: Cable B Distance
  - Typical unit: distance; use source unit
  - Interpretation: Reported cable b distance.
- Association: `cable_b_status`
  - Display label: Cable B Status
  - Typical unit: —
  - Interpretation: Reported cable b status.
- Association: `cable_c_distance`
  - Display label: Cable C Distance
  - Typical unit: distance; use source unit
  - Interpretation: Reported cable c distance.
- Association: `cable_c_status`
  - Display label: Cable C Status
  - Typical unit: —
  - Interpretation: Reported cable c status.
- Association: `cable_d_distance`
  - Display label: Cable D Distance
  - Typical unit: distance; use source unit
  - Interpretation: Reported cable d distance.
- Association: `cable_d_status`
  - Display label: Cable D Status
  - Typical unit: —
  - Interpretation: Reported cable d status.


#### Optical — Readings

- Association: `optical_module_status`
  - Display label: Module Status
  - Typical unit: —
  - Interpretation: `ready`, `data ready`, `normal`; `not ready`, `data not ready`, `fault`, `error` recognized.
- Association: `optical_loss_signal`
  - Display label: Loss of Signal
  - Typical unit: —
  - Interpretation: Asserted: `yes`, `true`, `loss`, `los`, `1`, `asserted`, `loss of signal`.
- Association: `optical_tx_fault`
  - Display label: Transmitter Fault
  - Typical unit: —
  - Interpretation: Asserted: `yes`, `true`, `fault`, `tx fault`, `1`, `asserted`.
- Association: `optical_temperature`
  - Display label: Temperature
  - Typical unit: °C
  - Interpretation: Reported temperature.
- Association: `optical_voltage`
  - Display label: Voltage
  - Typical unit: V
  - Interpretation: Reported voltage.
- Association: `optical_bias_current`
  - Display label: Bias Current
  - Typical unit: mA
  - Interpretation: Reported bias current.
- Association: `optical_rx_power`
  - Display label: RX Optical Power
  - Typical unit: dBm
  - Interpretation: Reported rx optical power.
- Association: `optical_tx_power`
  - Display label: TX Optical Power
  - Typical unit: dBm
  - Interpretation: Reported tx optical power.


#### Optical — Thresholds

- Association: `optical_temperature_low_alarm`
  - Display label: Temperature — Low Alarm
  - Typical unit: °C
  - Interpretation: Reported temperature — low alarm.
- Association: `optical_temperature_low_warning`
  - Display label: Temperature — Low Warning
  - Typical unit: °C
  - Interpretation: Reported temperature — low warning.
- Association: `optical_temperature_high_warning`
  - Display label: Temperature — High Warning
  - Typical unit: °C
  - Interpretation: Reported temperature — high warning.
- Association: `optical_temperature_high_alarm`
  - Display label: Temperature — High Alarm
  - Typical unit: °C
  - Interpretation: Reported temperature — high alarm.
- Association: `optical_voltage_low_alarm`
  - Display label: Voltage — Low Alarm
  - Typical unit: V
  - Interpretation: Reported voltage — low alarm.
- Association: `optical_voltage_low_warning`
  - Display label: Voltage — Low Warning
  - Typical unit: V
  - Interpretation: Reported voltage — low warning.
- Association: `optical_voltage_high_warning`
  - Display label: Voltage — High Warning
  - Typical unit: V
  - Interpretation: Reported voltage — high warning.
- Association: `optical_voltage_high_alarm`
  - Display label: Voltage — High Alarm
  - Typical unit: V
  - Interpretation: Reported voltage — high alarm.
- Association: `optical_bias_current_low_alarm`
  - Display label: Bias Current — Low Alarm
  - Typical unit: mA
  - Interpretation: Reported bias current — low alarm.
- Association: `optical_bias_current_low_warning`
  - Display label: Bias Current — Low Warning
  - Typical unit: mA
  - Interpretation: Reported bias current — low warning.
- Association: `optical_bias_current_high_warning`
  - Display label: Bias Current — High Warning
  - Typical unit: mA
  - Interpretation: Reported bias current — high warning.
- Association: `optical_bias_current_high_alarm`
  - Display label: Bias Current — High Alarm
  - Typical unit: mA
  - Interpretation: Reported bias current — high alarm.
- Association: `optical_rx_power_low_alarm`
  - Display label: RX Optical Power — Low Alarm
  - Typical unit: dBm
  - Interpretation: Reported rx optical power — low alarm.
- Association: `optical_rx_power_low_warning`
  - Display label: RX Optical Power — Low Warning
  - Typical unit: dBm
  - Interpretation: Reported rx optical power — low warning.
- Association: `optical_rx_power_high_warning`
  - Display label: RX Optical Power — High Warning
  - Typical unit: dBm
  - Interpretation: Reported rx optical power — high warning.
- Association: `optical_rx_power_high_alarm`
  - Display label: RX Optical Power — High Alarm
  - Typical unit: dBm
  - Interpretation: Reported rx optical power — high alarm.
- Association: `optical_tx_power_low_alarm`
  - Display label: TX Optical Power — Low Alarm
  - Typical unit: dBm
  - Interpretation: Reported tx optical power — low alarm.
- Association: `optical_tx_power_low_warning`
  - Display label: TX Optical Power — Low Warning
  - Typical unit: dBm
  - Interpretation: Reported tx optical power — low warning.
- Association: `optical_tx_power_high_warning`
  - Display label: TX Optical Power — High Warning
  - Typical unit: dBm
  - Interpretation: Reported tx optical power — high warning.
- Association: `optical_tx_power_high_alarm`
  - Display label: TX Optical Power — High Alarm
  - Typical unit: dBm
  - Interpretation: Reported tx optical power — high alarm.


#### Optical — Alarms

- Association: `optical_temperature_alarm`
  - Display label: Temperature
  - Typical unit: —
  - Interpretation: Reported state ending in `alarm` or `warning` drives optical indication.
- Association: `optical_voltage_alarm`
  - Display label: Voltage
  - Typical unit: —
  - Interpretation: Reported state ending in `alarm` or `warning` drives optical indication.
- Association: `optical_bias_current_alarm`
  - Display label: Bias Current
  - Typical unit: —
  - Interpretation: Reported state ending in `alarm` or `warning` drives optical indication.
- Association: `optical_rx_power_alarm`
  - Display label: RX Optical Power
  - Typical unit: —
  - Interpretation: Reported state ending in `alarm` or `warning` drives optical indication.
- Association: `optical_tx_power_alarm`
  - Display label: TX Optical Power
  - Typical unit: —
  - Interpretation: Reported state ending in `alarm` or `warning` drives optical indication.


### Formatting and state interpretation

- `speed`, `configured_speed`, `rx_speed` and `tx_speed` are displayed using decimal scaling from recognized source units `bps`, `kbps`, `Mbps`, `Gbps`, `Tbps`, `Pbps`, `Ebps`, `Zbps`, `Ybps`. The link-speed color model recognizes the negotiated speed from `speed`; a bare numeric value is interpreted as Mbps.
- `rx_bytes` and `tx_bytes` use decimal data units `B`, `KB`, `MB`, `GB`, `TB`, `PB`, `EB`, `ZB`, `YB`.
- Numeric presentation uses up to three decimals, no trailing zeros and comma thousands separators. Packet totals may be scaled by powers of 1,000. Text and unknown/unavailable readings are not converted to invented numbers.
- Utilization uses percentages; link blinking uses the maximum of available finite utilization values. PoE blinking uses an explicit percentage when present or derives it from power and capacity. The display clamps model percentages to 0–100.
- Optical threshold values are displayed as supplied. The predefined optical indication uses reported alarms and module/LOS/TX-fault status; it does not infer threshold alarms from raw measurements.


## Ethernet Port graphics and behavior

- The active renderer supports RJ45 and SFP above/below SVGs with integrated indicators or without integrated status and trunk indicators. A Cluster Card controls the displayed connector and its orientation. A definition contains sensor associations and optional behavior overrides, not graphical placement. The nine zones are independent and may be repurposed for any suitable entity-based behavior.

- RJ45 integrated and status-free graphics render at 52 × 52 and 52 × 42 px. SFP integrated and status-free graphics render at 62 × 54 and 62 × 44 px. All use their native SVG dimensions. The status-free graphics retain the housing, jack and optional pill overlay. External indicators can display the existing port color zones and blinking behavior. See dimensional standards.

### Color zones

- Zone name: `outer-outline`
  - SVG variable: `--ethernet-outer-outline`
  - Base default: `currentColor`
  - Predefined use: Overall health in registry mode
- Zone name: `jack-outline`
  - SVG variable: `--ethernet-jack-outline`
  - Base default: `#666666`
  - Predefined use: Administrative status
- Zone name: `port-bg`
  - SVG variable: `--ethernet-port-bg`
  - Base default: `#CCCCCC`
  - Predefined use: VLAN/PVID
- Zone name: `jack-bg`
  - SVG variable: `--ethernet-jack-bg`
  - Base default: `#FFFFFF`
  - Predefined use: Default or flow-control color
- Zone name: `alternate-status`
  - SVG variable: `--ethernet-alternate-status`
  - Base default: `#999999`
  - Predefined use: Alternate indicator mode
- Zone name: `link-status`
  - SVG variable: `--ethernet-link-status`
  - Base default: `#999999`
  - Predefined use: Negotiated speed and utilization
- Zone name: `trunk-status`
  - SVG variable: `--ethernet-trunk-status`
  - Base default: Matches `port-bg`
  - Predefined use: Tagged membership
- Zone name: `pill-bg`
  - SVG variable: `--ethernet-pill-bg`
  - Base default: `#666666` when labels present, otherwise matches `jack-bg`
  - Predefined use: LAG/LACP or custom labels
- Zone name: `pill-text`
  - SVG variable: `--ethernet-pill-text`
  - Base default: `#FFFFFF` when labels present, otherwise matches `jack-bg`
  - Predefined use: LAG/LACP or custom labels


- The model uses the following presets. `default_colors` changes the initial palette values for its specified zones; it is not an unconditional override of derived colors. For unconditional or entity-driven behavior use `zone_overrides`. All user-supplied colors are six RGB hex digits with an optional leading `#`. Quote colors in YAML (an unquoted leading `#` starts a comment).

#### Jack and alternate modes

- Parameter: `jack_mode`
  - Value: `default`
  - Behavior: Use the configured jack background baseline. Default for both port types.
- Parameter: `jack_mode`
  - Value: `flow`
  - Behavior: Set jack background from reported flow-control state.
- Parameter: `alternate_mode`
  - Value: `default`
  - Behavior: Use the alternate baseline, subject to port state gating.
- Parameter: `alternate_mode`
  - Value: `flow`
  - Behavior: Use flow-control state.
- Parameter: `alternate_mode`
  - Value: `poe`
  - Behavior: Use PoE delivery, class and utilization. Default for `rj45`.
- Parameter: `alternate_mode`
  - Value: `optical`
  - Behavior: Use reported optical module state, loss of signal, transmitter fault and alarms. Default for `sfp`.


- All four alternate values and both jack values are accepted for `rj45` and `sfp`. A mode is a predefined mapping, not a limit on user-defined uses of a color zone.

#### Health, administration and flow

- State: `unknown` / unavailable
  - Health color: `#999999`
  - Administrative color: `#999999`
  - Flow color: `#CCCCCC`
- State: `disabled`
  - Health color: `#666666`
  - Administrative color: `#666666`
  - Flow color: `#FFFFFF`
- State: `idle`
  - Health color: `#CCCC99`
  - Administrative color: —
  - Flow color: —
- State: `enabled`
  - Health color: —
  - Administrative color: `#00FF66`
  - Flow color: `#99CCFF`
- State: `healthy`
  - Health color: `#00FF66`
  - Administrative color: —
  - Flow color: —
- State: `warning`
  - Health color: `#FFCC00`
  - Administrative color: `#FFCC00`
  - Flow color: —
- State: `fault` / reported error
  - Health color: `#FF0000`
  - Administrative color: `#FF0000`
  - Flow color: —


#### Link status and speed

- The predefined model uses actual connection status and negotiated speed, not configured speed. When the port is administratively enabled and connected, known negotiated speeds use the following colors. Activity blinking uses the maximum available finite RX or TX utilization; if neither is numeric, the speed color stays solid. Disabled ports use dark gray; enabled ports reporting `disconnected`, `not present`, `lower layer down` or `dormant` use sand; other unrecognized or unavailable states use neutral gray.

- Mbps: 10
  - Color: `#FFFFFF`
- Mbps: 100
  - Color: `#FF9900`
- Mbps: 1000
  - Color: `#00FF66`
- Mbps: 2500
  - Color: `#0033FF`
- Mbps: 5000
  - Color: `#9900FF`
- Mbps: 10000
  - Color: `#00CCCC`
- Mbps: 25000
  - Color: `#FFFF00`
- Mbps: 40000
  - Color: `#FF3399`
- Mbps: 100000
  - Color: `#00FFFF`
- Mbps: 400000
  - Color: `#3333CC`


#### PoE

- With `alternate_mode: poe`, disabled PoE uses `#666666`, `off` / `turning on` uses `#CCCC99`, unavailable or unrecognized information uses `#999999`, and reported PoE faults use `#FF0000`. When an enabled connected port reports PoE delivery (`on`), the reported class sets the color.

- Class: `0`
  - Color: `#FFFF99`
- Class: `1`
  - Color: `#CCFFCC`
- Class: `2`
  - Color: `#FFFF00`
- Class: `3`
  - Color: `#CCFF33`
- Class: `4`
  - Color: `#FFCC00`
- Class: `5`
  - Color: `#FF9900`
- Class: `6`
  - Color: `#FF6600`
- Class: `7`
  - Color: `#FF0000`
- Class: `8`
  - Color: `#CC0033`


- `poe_blink_percentage` takes precedence when finite. Otherwise, percentage is actual power divided by the positive capacity reference, multiplied by 100. The reference uses `poe_capacity`, falling back to a reported standard (`af`: 15.4 W; `at`: 30 W; `bt3`: 60 W; `bt4`: 90 W). When both capacity and a positive `poe_limit` are supplied, use the smaller reference. Percentages are clamped to 0–100. An unknown class or missing percentage does not generate a simulated delivery reading. Reported `overload`, `short`, `short circuit`, `nonstandard pd`, `high voltage`, `low voltage`, `hardware fault`, `overtemperature`, `budget denied`, `fault`, `error` are fault states. These preset behaviors do not restrict zone overrides.

#### Optical, VLAN and aggregation

- With `alternate_mode: optical`, reported alarm or transmitter/module fault uses `#FF0000`, warning uses `#FFCC00`, loss of signal uses `#CCCC99`, ready/normal uses `#00FF66`, and unknown uses `#999999`. The connected/enabled state gates the predefined optical and PoE modes. No thresholds or hardware readings are inferred from absence of data.

- `port-bg` uses the parent unit's assigned VLAN color, falling back to VLAN 1 and then `#CCCCCC`. Tagged membership uses `#003366`. An untagged marker matches the final port background, including its animation, unless `trunk-status` has an explicit zone override. LAG membership sets a pill: static `G` and group number; dynamic/LACP `C`, `P` and group number. If all pill labels are empty, the pill is hidden.

### Independent zone overrides

- `zone_overrides` is an optional mapping keyed by the exact zone names in the first table. Each zone entry is a mapping with the following optional parameters. No particular zone is limited to a predefined meaning.

- Parameter: `color`
  - Default when omitted: Predefined current zone color
  - Options / range: Six RGB hex digits, optional `#`
- Parameter: `color_entity`
  - Default when omitted: Omitted
  - Options / range: Entity reference yielding RGB hex text
- Parameter: `percentage`
  - Default when omitted: Current predefined animation percentage, or `0`
  - Options / range: Number 0–100
- Parameter: `percentage_entity`
  - Default when omitted: Omitted
  - Options / range: Entity reference yielding a finite number or number with `%`; clamped to 0–100
- Parameter: `background`
  - Default when omitted: Existing animation background, then configured/default zone color; non-hex fallback `#666666`
  - Options / range: Six RGB hex digits, optional `#`
- Parameter: `background_entity`
  - Default when omitted: Omitted
  - Options / range: Entity reference yielding RGB hex text
- Parameter: `alternate_color`
  - Default when omitted: Current predefined alternate color, or omitted
  - Options / range: Six RGB hex digits, optional `#`
- Parameter: `alternate_color_entity`
  - Default when omitted: Omitted
  - Options / range: Entity reference yielding RGB hex text
- Parameter: `steps`
  - Default when omitted: Existing timing or `1`
  - Options / range: Integer 1–5
- Parameter: `alternate_steps`
  - Default when omitted: Existing timing or `0`
  - Options / range: Integer 0–5
- Parameter: `cycles`
  - Default when omitted: Existing timing or `1`
  - Options / range: Integer 1–5
- Parameter: `alternate_cycles`
  - Default when omitted: Existing timing or `0`
  - Options / range: Integer 0–5
- Parameter: `rate`
  - Default when omitted: Existing timing or `2500`
  - Options / range: Integer 2500–10000 milliseconds


- Entity references follow the association syntax but may point to any suitable HA entity or attribute, independently of the standardized association catalog. A matching `rules` entry takes precedence. Otherwise a readable value suitable for the graphical property takes precedence over the fixed value, then the predefined model. `percentage: 0` explicitly requests a solid color. Colors and animations are evaluated from current HA states. `blink_enabled: false` disables every animation, including overrides. Reduced-motion preference also suppresses animation in the renderer.

- Example of repurposing the jack outline to display a static color and blink independently of administrative status:

```yaml
zone_overrides:
  jack-outline:
    color: '#0066CC'
    background: '#666666'
    percentage: 40
    steps: 2
    cycles: 2
    rate: 3000
```

- An entity-driven example using a configured switch utilization sensor as the percentage source for the same zone:

```yaml
zone_overrides:
  jack-outline:
    color: '#0066CC'
    background: '#666666'
    percentage_entity: sensor.example_switch_port_47_rx_utilization
    percentage: 0
```

- Use the actual entity in your installation. A color source can be any entity whose reading is a valid six-digit RGB hex string. Independent overrides run after the predefined model and fault rules, so they may also intentionally replace predefined fault and disconnected indications. No user-provided script is executed by the renderer.

### Blink timing

- `blink_timing` accepts a mapping from the nine zone names to the timing fields below. It modifies a predefined animation; use `zone_overrides` to introduce a custom animation when no predefined animation exists.

- Field: `steps`
  - Default: `1`
  - Range: Integer 1–5
- Field: `cycles`
  - Default: `1`
  - Range: Integer 1–5
- Field: `alternate_color`
  - Default: Omitted
  - Range: Six RGB hex digits, optional `#`
- Field: `alternate_steps`
  - Default: `0`
  - Range: Integer 0–5
- Field: `alternate_cycles`
  - Default: `0`
  - Range: Integer 0–5
- Field: `rate`
  - Default: `2500`
  - Range: Integer 2500–10000 ms


- For positive percentages, the renderer divides activity into ten bands. The step duration is `rate × (11 − ceil(percentage / 10)) / 10`; the renderer enforces a minimum 250 ms visible interval. Each cycle contains the selected number of primary color steps followed by a background step. The alternate sequence is enabled only when its color is valid and both alternate counts are positive. `0` uses a steady primary color. Timing changes preserve the phase when the sequence is unchanged.

### Pill labels

- `pill_labels` optionally overrides the three existing LAG pill text positions so the pill colors can be used independently of reported aggregation. Each entry has an optional `text` and `entity` property. When present, a valid entity reading takes precedence; unavailable or unknown readings use `text` (default empty). An omitted position retains its predefined LAG value.

- Position: `top`
  - `text` length: 0–1 Unicode code points
  - `entity`: Optional entity reference
- Position: `bottom`
  - `text` length: 0–1 Unicode code points
  - `entity`: Optional entity reference
- Position: `number`
  - `text` length: 0–2 Unicode code points
  - `entity`: Optional entity reference


- Static labels use the shared description text rules; entity readings are rendered as text and truncated to the position length. At least one nonempty label is necessary for the pill to be visible. When custom labels make a previously empty pill visible, its baseline colors are `#666666` and `#FFFFFF` unless `default_colors` or `zone_overrides` specify different values.


## Cluster Card

- A Cluster Card represents an independent physical group of ports or positioned Panels. Switch clusters display active RJ45 or SFP graphics driven by Ethernet Port Definitions. Patch panels display status-free passive RJ45 connectors. Console clusters display passive connectors, with an individual connector type at each occupied position. Clusters own their appearance, numbering, descriptions, port assignments and passive connector settings. They can be displayed independently or placed within a Unit Card.

### Create and display

- Open Home Assistant **Settings → Tools → Actions**. Create a cluster using the registry action below, or import the four example definitions.

```yaml
action: rackcardstudio.create
data:
  request_id: example-cluster-1
  items:
    - category: clusters
      type: swi
      record:
        cluster_name: Left RJ45 for Example Switch
        port_type: rj45
        rows: 2
        columns: 6
        show_port_numbers: true
```

- The registry generates `cluster_id` and returns it in `results`. Use the returned identifier in the dashboard YAML:

```yaml
type: custom:rackcardstudio-cluster
cluster_id: cid_swi_1
language: auto
```

- Dashboard key: `type`
  - Default: Required
  - Accepted values: `custom:rackcardstudio-cluster` (the `custom:ethernet-network-cluster` tag is also registered for this renderer)
- Dashboard key: `cluster_id`
  - Default: Required
  - Accepted values: Existing canonical cluster ID: `cid_swi_N`, `cid_pp_N`, `cid_con_N`, `cid_custom_N`, where `N` is a positive integer without leading zeros.
- Dashboard key: `language`
  - Default: `auto`
  - Accepted values: Any BCP 47 language tag or `auto`
- Dashboard key: `reserve_number_rows`
  - Default: `[]`
  - Accepted values: Console only: list of unique existing row numbers `1`, `2`, or both, to reserve empty number-label space for visual alignment while `show_port_numbers` is `false`.
  - Validation: Additional height must fit within the allocated Cluster height and must not overlap a Panel placement without custom CSS.
  - Invalid reservation: Dashboard error; no clipped or resized artwork.


- The card uses the registry definition, not a separate persistent YAML file. Dashboard YAML only selects the definition and presentation language. See registry operations for create, import, update, replace, delete, query and export.

### Types and dimensions

- `type` in the registry action selects the cluster category's type code. The registry stores the same code as `cluster_type`; supplying a conflicting `cluster_type` in `record` is invalid.

- Type code: `swi`
  - Physical representation: Active RJ45 switch cluster
  - Accepted `port_type` values: `rj45`
  - Default `port_type`: `rj45`
  - `rows`: 1–2
  - `columns`: 1–16
- Type code: `swi`
  - Physical representation: Active SFP switch cluster
  - Accepted `port_type` values: `sfp`
  - Default `port_type`: `rj45`
  - `rows`: 1–2
  - `columns`: 1–8
- Type code: `pp`
  - Physical representation: Passive patch panel
  - Accepted `port_type` values: `rj45`
  - Default `port_type`: `rj45`
  - `rows`: 1–2
  - `columns`: 1–24
- Type code: `con`
  - Physical representation: Passive console
  - Accepted `port_type` values: `rj45`, `sfp`, `db9`, `db9-with-screws`, `usb-a`, `usb-c`, `usb-mini-b`, `usb-micro-b`
  - Default `port_type`: `rj45`
  - `rows`: 1–2
  - `columns`: 1–2


- For a console, `port_type` is the default connector type for new occupied positions. Its individual positions may use different connector types. A switch cluster has one active port type throughout. A patch panel uses passive RJ45 only. Defaults for `rows` and `columns` are both `1` in predefined types; custom Clusters use zero columns. Both values are integers. Column limits refer to physical grid positions, not occupied positions.

### Cluster definition parameters

- Key: `cluster_id`
  - Default: Registry-generated
  - Accepted values and restrictions: `cid_swi_N`, `cid_pp_N`, `cid_con_N`, `cid_custom_N`; exclude from creation and edit `record`.
- Key: `cluster_name`
  - Default: Required
  - Accepted values and restrictions: 3–32 Unicode characters; case-insensitive unique name in `clusters`, with no leading or trailing whitespace. See validation.
- Key: `cluster_type`
  - Default: Action `type`
  - Accepted values and restrictions: `swi`, `pp`, `con`, `custom`; must match the action type if supplied.
- Key: `port_type`
  - Default: `rj45`
  - Accepted values and restrictions: `swi`: `rj45`, `sfp`; `pp`: `rj45`; `con`: `rj45`, `sfp`, `db9`, `db9-with-screws`, `usb-a`, `usb-c`, `usb-mini-b`, `usb-micro-b`.
- Key: `rows`
  - Default: `1`
  - Accepted values and restrictions: Integer 1–2.
- Key: `columns`
  - Default: `1`
  - Accepted values and restrictions: Integer 1–16 for `swi`/`rj45`; 1–8 for `swi`/`sfp`; 1–24 for `pp`; 1–2 for `con`.
- Key: `staggering`
  - Default: `none`
  - Accepted values and restrictions: `swi`, `pp`: `none`, `staggered_use`, `staggered_skip`; `con`: `none`.
- Key: `empty_positions`
  - Default: `[]`
  - Accepted values and restrictions: `con` only; list of unique valid `R##C##` coordinates within the grid. Omit for `swi` and `pp`. At least one occupied position must remain.
- Key: `start_port`
  - Default: `1`
  - Accepted values and restrictions: Integer 1–999; the final occupied port number must not exceed 999.
- Key: `step`
  - Default: `1`
  - Accepted values and restrictions: One row: `1`, `2`; two rows: `1`.
- Key: `numbering`
  - Default: `vertical`
  - Accepted values and restrictions: `vertical`, `horizontal`.
- Key: `graphic_style`
  - Default: `integrated` when omitted
  - Accepted values and restrictions: Switch clusters: `integrated`, `status_free`. Passive Ethernet connectors always use status-free graphics.
- Key: `information_areas`
  - Default: `[]` when omitted
  - Accepted values and restrictions: Multiple images or tables per position: above, below and between. See below.
- Key: `top_graphic`
  - Default: `above`
  - Accepted values and restrictions: `above`, `below`; applies to row 1.
- Key: `bottom_graphic`
  - Default: `below`
  - Accepted values and restrictions: `above`, `below`; applies to row 2.
- Key: `show_port_numbers`
  - Default: `false`
  - Accepted values and restrictions: `true`, `false`.
- Key: `port_number_digits`
  - Default: `2`
  - Accepted values and restrictions: Integer `1`, `2`, `3`; minimum number of displayed digits, using leading zeros. Does not truncate larger numbers.
- Key: `show_description`
  - Default: `false`
  - Accepted values and restrictions: `true`, `false`.
- Key: `top_row_order`
  - Default: `[number, description, graphic]`
  - Accepted values and restrictions: Four exact arrays listed below.
- Key: `bottom_row_order`
  - Default: `[graphic, description, number]`
  - Accepted values and restrictions: Four exact arrays listed below.
- Key: `show_border`
  - Default: `true`
  - Accepted values and restrictions: `true`, `false`.
- Key: `border_color`
  - Default: `#999999`
  - Accepted values and restrictions: RGB hexadecimal string `#RRGGBB`, stored uppercase. Quote in YAML.
- Key: `border_width`
  - Default: `1`
  - Accepted values and restrictions: Integer 0–2 px.
- Key: `border_radius`
  - Default: `2`
  - Accepted values and restrictions: Integer 0–4 px.
- Key: `padding_inside`
  - Default: `2`
  - Accepted values and restrictions: Integer 0–5 px between the border and contents.
- Key: `padding_outside`
  - Default: `2`
  - Accepted values and restrictions: Integer 0–5 px outside the cluster grid.
- Key: `horizontal_padding_between_ports`, `vertical_padding_between_ports`
  - Default: `2` each
  - Accepted values and restrictions: Independent integer 0–4 px gaps.
- Key: `unit_size`
  - Default: `1`
  - Accepted values and restrictions: Integer 1–4, matching parent Unit.
- Key: `perimeter`
  - Default: `true`
  - Accepted values and restrictions: Optional five-pixel perimeter.
- Key: `panels`
  - Default: `[]`
  - Accepted values and restrictions: Panel placements with `panel_id`, `x`, `y`.
- Key: `css`, `css_file`
  - Default: Empty
  - Accepted values and restrictions: Optional scoped custom CSS.
- Key: `background_color`
  - Default: `#000000`
  - Accepted values and restrictions: Six-digit hex or `transparent`; mounted transparent backgrounds inherit Rack BG.
- Key: `parent_unit_id`
  - Default: `null`
  - Accepted values and restrictions: `null` or an existing compatible Unit ID, `unit_<type>_<number>`. Parent placement is managed by the Unit.
- Key: `ports`
  - Default: `{}` on input
  - Accepted values and restrictions: Mapping of occupied `R##C##` positions to type-specific port records. Omitted positions receive their defaults. The registry stores every occupied position.


- With `perimeter: true`, the sum of `border_width`, `padding_inside` and `padding_outside` must equal exactly 5 px per side. Predefined Clusters require the stored border and padding values to total 5 px even with `perimeter: false`; disabled perimeters consume no space. When `show_border` is `false`, the renderer adds the configured border width to the effective inside padding; stored values remain unchanged. See dimensional standards.

#### Row arrangements

- Both `top_row_order` and `bottom_row_order` accept these exact arrays:

```yaml
- [number, description, graphic]
- [description, number, graphic]
- [graphic, number, description]
- [graphic, description, number]
```

- The order is top to bottom within the port stack. A graphic is always first or last. Hidden numbers or descriptions are omitted when rendering. The editor shows distinct arrangements for the visible elements and retains the stored full order when a field is hidden. In a one-row cluster, only the upper row's orientation and arrangement are used.

#### Coordinates, staggering and numbering

- Coordinates identify physical grid positions, independent of displayed numbers. `R01C04` is row 1, column 4. `R02C04` is row 2, column 4. Both parts use two digits, including leading zeros.

- `staggering`: `none`
  - Occupied grid positions: All positions except console `empty_positions`.
- `staggering`: `staggered_use`
  - Occupied grid positions: Positions where row plus column is even: `R01C01`, `R02C02`, `R01C03`, etc.
- `staggering`: `staggered_skip`
  - Occupied grid positions: Positions where row plus column is odd: `R01C02`, `R02C01`, `R01C04`, etc.


- A 2×10 staggered cluster contains 10 occupied ports within 20 physical positions. Empty positions reserve graphical space and receive no number or port record. `vertical` visits columns left to right, upper position before lower position; `horizontal` visits the upper row left to right, then the lower row. Only occupied positions receive successive numbers. One-row `step: 2` skips every second number. For example, starting at `1` with six positions gives `1, 3, 5, 7, 9, 11`. Numbering never determines the registry position or the identity of an Ethernet Port Definition.

#### Description display

- Port descriptions are plain multiline text. They accept 0–512 Unicode characters, with no leading or trailing whitespace unless empty. LF line breaks are stored as text, not HTML markup. CRLF and CR input is normalized to LF. See validation for the complete text rules. The cluster label displays the first line only in a native-width column with centered 9 px text, 9 px line height, no wrapping and width-based ellipsis. Each visible label occupies 9 px, with a 1 px gap between adjacent labels or a label and the graphic. The full stored description, including hard line breaks, remains available in the configuration interface and the label tooltip. Extended information is a separate field displayed as multiline plain text in its popup.

#### External information areas

- Use `information_areas` in a cluster's YAML registry record to place information outside the physical port stacks. Each position accepts multiple tables or images: `above` the upper row, `below` the last row, or `between` two rows. One-row clusters cannot use `between`. Existing row arrangements remain available for any labels not placed in a table. Set `information_areas: []` to remove the areas.

- A table spans the cluster's port columns. One-row clusters use one cell per native-width column; two-row clusters use two half-column cells per column in upper/lower order. Empty port positions leave their corresponding cells blank. Table rows are rendered in the supplied order:

- `kind`: `number`
  - Height: 10 px
  - Content: Calculated port number with the cluster's digit format.
- `kind`: `description`
  - Height: 10 px
  - Content: First line of the stored port description.
- `kind`: `indicator`
  - Height: Native indicator height
  - Content: Live SVG status indicator; switch clusters only.
- `kind`: `direction`
  - Height: 10 px
  - Content: Up arrow for upper-row ports, down arrow for lower-row ports.


- Number and description rows display their information even when the corresponding ordinary stack label is hidden, and replace that label inside the stacks. An indicator row requires `icon` (a `generic-status-*` SVG basename without `.svg`) and `zone` (one of the nine Ethernet color zones). Bordered circles accept an optional six-digit `border_color`; the default is `#666666`. Each indicator uses its port definition's existing colors and blink timing, including reduced-motion preferences. No additional sensor association is required. A table accepts 1–12 rows.

```yaml
port_type: rj45
rows: 2
columns: 8
graphic_style: status_free
numbering: vertical
port_number_digits: 1
information_areas:
  - position: above
    type: table
    rows:
      - kind: number
      - kind: indicator
        icon: generic-status-rectangle-standard
        zone: link-status
      - kind: direction
```

- An image area uses `type: image`, an absolute HA media path or HTTP(S) image URL in `source`, and `height` (1–672 px, subject to the containing Cluster’s available height). The image is contained and centered without stretching. Store local media in `/config/www/` and reference it as `/local/...`. Portable exports retain image source references and dimensions; review them before sharing. The information-area options are configured through YAML actions; Per Cluster configuration also exposes the integrated/status-free graphic selection. See external information examples and dimensions.


### Per-port configuration

- Every occupied position accepts `description`, default `""`, with the description rules above. Additional fields are defined by the cluster type.

#### Active switch (`swi`)

- Key: `port_id`
  - Default: `epc_rj45_0` for `rj45`; `epc_sfp_0` for `sfp`
  - Accepted values: Existing compatible Ethernet Port Definition ID, or the corresponding built-in generic ID.
- Key: `description`
  - Default: `""`
  - Accepted values: Plain multiline text, 0–512 Unicode characters.


- Active clusters use the regular active RJ45/SFP graphics for generic and configured ports. Row orientation controls the above/below graphic. The two generic definitions can be assigned to any number of positions; they require no separate YAML definition. A custom Ethernet Port Definition may appear only once within the same cluster.

- **Cross-cluster port reuse is a supported feature.** The same custom Ethernet Port Definition may be assigned to different independent clusters to represent the same physical hardware in multiple dashboard layouts. Each cluster retains its own descriptions, numbering, orientation and appearance. The association and graphics behavior remain defined once in the Ethernet Port Definition. Deleting or changing the type of a referenced Ethernet Port Definition requires first resolving incompatible cluster references.

- To use hardware data, create the Ethernet Port Definition with actual Home Assistant entity associations through registry YAML actions. Assign its returned ID to an occupied position. The active information popup shows configured associations and reads the current HA entity values. A generic port or a definition without configured information has no active information popup. The renderer uses the parent Unit's VLAN colors when supplied, otherwise the default VLAN background `#CCCCCC`. The cluster does not duplicate or edit hardware associations.

```yaml
ports:
  R01C01:
    port_id: epc_rj45_1
    description: Router
  R02C01:
    port_id: epc_rj45_0
    description: Spare
```

- Use an existing port ID or a quoted `@alias` in a bulk import. Port assignments are validated when saving or importing; incompatible media and repeated custom IDs in a single cluster are rejected.

#### Patch panel (`pp`)

- Key: `description`
  - Default: `""`
  - Accepted values: Plain multiline text, 0–512 characters.
- Key: `outline`
  - Default: `#666666`
  - Accepted values: RGB hex string `#RRGGBB`, stored uppercase.
- Key: `bg`
  - Default: `#FFFFFF`
  - Accepted values: RGB hex string `#RRGGBB`, stored uppercase.
- Key: `information`
  - Default: `""`
  - Accepted values: Plain multiline text, 0–512 characters, using the same text validation rules.


- Every occupied position uses a status-free passive RJ45 graphic. The row's orientation determines its graphic. `outline` colors the housing and jack outlines, and `bg` colors the jack background. A nonempty `information` value opens an informational popup when tapped, with left-aligned text and preserved line breaks. An empty value does not open a popup. No Ethernet Port Definition is required.

#### Console (`con`)

- All four patch-panel port fields are available, plus:

- Key: `connector`
  - Default: Cluster `port_type`
  - Accepted values: `rj45`, `sfp`, `db9`, `db9-with-screws`, `usb-a`, `usb-c`, `usb-mini-b`, `usb-micro-b`.
- Key: `orientation`
  - Default: Omitted; inherits `top_graphic` or `bottom_graphic`
  - Accepted values: `above`, `below`; omit to inherit the corresponding row.


- USB-C uses one symmetrical SVG for both orientations. RJ45 and SFP use status-free graphics at 42 and 44 px high respectively. All other passive connectors use the corresponding above/below SVG. Setting a console position to empty removes its record, including connector selection, colors, description and extended information. Reoccupying it creates a new default record. At least one occupied position is required. Empty positions can be selected in the configuration popup using their coordinates.

### Graphical configuration

- Administrators can long-press an occupied position to open Cluster Configuration in **Per Port** mode with that coordinate selected. A keyboard user can press Shift+Enter on a focused port. The position selector stays available at the top of Per Port mode. Switch to **Per Cluster** to edit layout and appearance. The popup shows the current cluster ID above the mode selector, and does not display port graphics or hardware sensor association fields.

- The active-port selector lists compatible Ethernet Port Definitions by name and ID and excludes custom definitions already assigned elsewhere in the same cluster. Generic definitions remain selectable. For a patch panel, Per Port mode exposes description, outline, background and extended information. For a console, it additionally exposes the empty-position toggle, connector type and orientation.

- The popup hides irrelevant fields: border color, width and radius when the border is off; numbering controls when numbers are hidden; lower-row controls for one-row clusters; staggering for consoles; and unavailable arrangement choices. Padding remains available even without a border. Set the independent `perimeter` option through a registry action; it is not a separate toggle in this popup. Hidden valid settings are retained. When both Save and Discard are displayed they share the available width equally; when clean, Save occupies the full width. Navigation with unsaved edits asks whether to Discard or Save, and continues only after the chosen operation succeeds. Clicking X or outside the popup discards unsaved edits. Save writes only the selected configuration screen to the registry.

### Changing dimensions and types

- Reducing rows or columns, changing the cluster type or default port type, or removing occupied positions requires confirmation. In YAML actions, put `confirm_destructive: true` on the update or replace item (not inside `record`). The graphical editor asks for confirmation before performing the operation.

```yaml
action: rackcardstudio.update
data:
  request_id: reduce-cluster-1
  items:
    - id: cid_swi_1
      confirm_destructive: true
      record:
        columns: 4
```

- With confirmation, removed position records are deleted from the registry, not retained for future expansion. Compatible fields at remaining positions, including per-port PST alternate properties, survive when `ports` is omitted from an update. Incompatible active assignments reset to the corresponding generic port. Passive fields are deleted when converting to an active switch cluster; active assignments are deleted when converting to a passive cluster. Console-only connector and orientation overrides are removed when converting to another cluster type. Reducing a two-row cluster to one row retains the upper row's data. Expanding again creates default records for newly occupied positions. Hidden display settings are not removed merely because a toggle is off. On confirmed conversion to a passive cluster, inherited indicator rows are removed; on confirmed reduction to one row, an inherited between area is removed. Explicit incompatible areas are rejected.

- A type change retains the numeric identity, generates the new prefix and updates registry references atomically. For example, `cid_swi_1` becomes `cid_pp_1`. References written in external dashboard YAML must be updated to the returned ID. A conflicting reference blocks the entire change. Use a new `request_id` for each new operation. A supplied `ports` mapping replaces the entire mapping; only occupied positions may be supplied. If a structural update omits `ports`, the registry performs the compatible-data cleanup automatically. `replace` applies defaults to omitted fields and replaces the complete definition. Destructive confirmation is required for both operations.

### Examples

- Four cluster definitions: 2×8 RJ45 with vertical numbering and custom border; 1×6 SFP below graphics with skipped numbers; 2×10 staggered patch panel with three-digit numbers and descriptions; bordered vertical console with USB-C above RJ45.
- Full-width Cluster Examples dashboard: displays the four imported definitions. Use the actual IDs returned by the import.

- The default background is black, with automatic contrasting label text. Explicit colors remain unchanged in a Rack; transparent backgrounds inherit the Rack BG. Parent ownership is derived from Unit placements.


### Custom clusters

- A `custom` Cluster (`cid_custom_N`) contains Panels without a predefined port grid. Its width is derived from Panel positions and sizes; its height fills the Unit interior. Custom Clusters have `columns: 0`, empty `ports`, and no information areas. They require nonempty positioned Panel content. All Cluster widths are limited to 1632 px; actual placement must fit the containing Unit. Predefined Clusters can also include positioned Panels. Set `unit_size` (1–4), optional `perimeter`, and `panels`. Use custom CSS to arrange the contents. The Unit accepts Clusters only, not direct Panels. See example.


### Exact record field specifications

#### Common record properties

- `cluster_name`
  - Type: string
  - Required: Yes
  - Format: `"name"`
- `rows`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 2
- `start_port`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 999
- `step`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Accepted values: `1`, `2`
- `numbering`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"vertical"`
  - Accepted values: `"horizontal"`, `"vertical"`
- `top_graphic`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"above"`
  - Accepted values: `"above"`, `"below"`
- `bottom_graphic`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"below"`
  - Accepted values: `"above"`, `"below"`
- `show_port_numbers`, `show_description`
  - Type: boolean
  - Required: No; conditional rules may apply
  - Default: `false`
- `port_number_digits`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `2`
  - Minimum: 1
  - Maximum: 3
- `top_row_order`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `["number", "description", "graphic"]`
  - Accepted values: `["number", "description", "graphic"]`, `["description", "number", "graphic"]`, `["graphic", "number", "description"]`, `["graphic", "description", "number"]`
- `bottom_row_order`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `["graphic", "description", "number"]`
  - Accepted values: `["number", "description", "graphic"]`, `["description", "number", "graphic"]`, `["graphic", "number", "description"]`, `["graphic", "description", "number"]`
- `show_border`, `perimeter`
  - Type: boolean
  - Required: No; conditional rules may apply
  - Default: `true`
- `border_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#999999"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `border_width`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 0
  - Maximum: 2
- `border_radius`, `horizontal_padding_between_ports`, `vertical_padding_between_ports`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `2`
  - Minimum: 0
  - Maximum: 4
- `padding_inside`, `padding_outside`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `2`
  - Minimum: 0
  - Maximum: 5
- `parent_unit_id`
  - Default: `null`
  - Input: Registry-managed; omit when authoring a definition
- `background_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"(?:transparent|#[0-9A-Fa-f]{6})"`
- `graphic_style`
  - Type: string
  - Required: No; conditional rules may apply
  - Accepted values: `"integrated"`, `"status_free"`
- `information_areas`
  - Type: array
  - Required: No; conditional rules may apply
  - Maximum length: 64
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `height`
        - Type: integer
        - Required: No; conditional rules may apply
        - Minimum: 1
        - Maximum: 672
      - `position`
        - Type: string
        - Required: Yes
        - Accepted values: `"above"`, `"below"`, `"between"`
      - `rows`
        - Type: array
        - Required: No; conditional rules may apply
        - Minimum length: 1
        - Maximum length: 12
        - Array item:
          - Type: object
          - Other keys: Rejected
          - Fields:
            - `border_color`
              - Type: string
              - Required: No; conditional rules may apply
              - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
            - `icon`
              - Type: string
              - Required: No; conditional rules may apply
              - Accepted values: `"generic-status-circle-large-border-1px"`, `"generic-status-circle-large-border-2px"`, `"generic-status-circle-large"`, `"generic-status-circle-small-border-1px"`, `"generic-status-circle-small-border-2px"`, `"generic-status-circle-small"`, `"generic-status-circle-standard-border-1px"`, `"generic-status-circle-standard-border-2px"`, `"generic-status-circle-standard"`, `"generic-status-circle-xlarge-border-1px"`, `"generic-status-circle-xlarge-border-2px"`, `"generic-status-circle-xlarge"`, `"generic-status-rectangle-large"`, `"generic-status-rectangle-small"`, `"generic-status-rectangle-standard"`, `"generic-status-rectangle-xlarge"`, `"generic-status-rectangle-xxs"`, `"generic-status-rectangle-xs"`
            - `kind`
              - Type: string
              - Required: Yes
              - Accepted values: `"number"`, `"description"`, `"indicator"`, `"direction"`
            - `zone`
              - Type: string
              - Required: No; conditional rules may apply
              - Accepted values: `"link-status"`, `"alternate-status"`, `"trunk-status"`, `"outer-outline"`, `"jack-outline"`, `"port-bg"`, `"jack-bg"`, `"pill-bg"`, `"pill-text"`
      - `source`
        - Type: string
        - Required: No; conditional rules may apply
        - Minimum length: 1
        - Maximum length: 2048
      - `type`
        - Type: string
        - Required: Yes
        - Accepted values: `"image"`, `"table"`
- `css`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `""`
  - Maximum length: 65536
- `css_file`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `""`
  - Maximum length: 2048
- `unit_size`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 4
- `panels`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 128
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `panel_id`
        - Type: string
        - Required: Yes
        - Maximum length: 128
      - `x`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `y`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671
- `layout_width`
  - Type: integer
  - Default: `0`
  - Minimum: 0
  - Maximum: 1632
  - Input: Registry-managed; omit when authoring a definition
- `layout_height`
  - Type: integer
  - Default: `0`
  - Minimum: 0
  - Maximum: 672
  - Input: Registry-managed; omit when authoring a definition

#### Type `swi`

- `cluster_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"swi"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `columns`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 16
- `port_type`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"rj45"`
  - Accepted values: `"rj45"`, `"sfp"`
- `ports`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Allowed, with the value specification below
  - Additional mapping value:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `description`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Format: `"description"`
      - `port_id`
        - Type: string
        - Required: No; conditional rules may apply
- `staggering`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"none"`
  - Accepted values: `"none"`, `"staggered_use"`, `"staggered_skip"`

#### Type `pp`

- `cluster_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"pp"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `columns`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 24
- `port_type`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"rj45"`
  - Accepted values: `"rj45"`
- `ports`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Allowed, with the value specification below
  - Additional mapping value:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `bg`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"#FFFFFF"`
        - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
      - `description`, `information`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Format: `"description"`
      - `outline`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"#666666"`
        - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `staggering`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"none"`
  - Accepted values: `"none"`, `"staggered_use"`, `"staggered_skip"`

#### Type `con`

- `cluster_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"con"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `columns`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 2
- `empty_positions`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Array item:
    - Type: string
    - Full-match pattern: `"R[0-9]{2}C[0-9]{2}"`
- `port_type`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"rj45"`
  - Accepted values: `"rj45"`, `"sfp"`, `"db9"`, `"usb-a"`, `"usb-c"`, `"usb-mini-b"`, `"usb-micro-b"`, `"db9-with-screws"`
- `ports`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Allowed, with the value specification below
  - Additional mapping value:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `bg`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"#FFFFFF"`
        - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
      - `connector`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"rj45"`, `"sfp"`, `"db9"`, `"usb-a"`, `"usb-c"`, `"usb-mini-b"`, `"usb-micro-b"`, `"db9-with-screws"`
      - `description`, `information`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Format: `"description"`
      - `orientation`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"above"`, `"below"`
      - `outline`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"#666666"`
        - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `staggering`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"none"`
  - Accepted values: `"none"`

#### Type `custom`

- `cluster_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"custom"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `columns`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `0`
  - Minimum: 0
  - Maximum: 0
- `port_type`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"rj45"`
  - Accepted values: `"rj45"`
- `ports`
  - Type: object
  - Required: No; conditional rules may apply
  - Default: `{}`
  - Other keys: Rejected
- `staggering`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"none"`
  - Accepted values: `"none"`


## Panel Card

- A Panel is a reusable, freely dimensioned content container. It can be displayed standalone, placed in a Cluster or nested in another Panel. Its own CSS and contents determine appearance; there is no built-in perimeter or U height. A Panel may have actions and can act as a button, switch or selector without a special button graphic.

- Create through Settings → Tools → Actions using `category: panels`, `type: table`, `card`, `media` or `custom`, and a `record`. The registry allocates `panel_id`. A standalone dashboard card uses `type: custom:rackcardstudio-panel` and `panel_id: panel_table_1` (substitute actual ID).

- Property: `panel_name`
  - Meaning: Unique 3–32 character name
- Property: `background_color`
  - Meaning: Default #000000, or transparent
- Property: `components`
  - Meaning: Positioned content list; `custom` permits mixed kinds
- Property: `panels`
  - Meaning: Nested Panel placements: `panel_id`, `x`, `y` (default zero)
- Property: `css`, `css_file`
  - Meaning: Optional scoped custom CSS and local stylesheet
- Property: `actions`
  - Meaning: Independent interactive actions
- Property: `default_action_id`
  - Meaning: Optional default action, generated from the first action if omitted
- Property: `layout_width`, `layout_height`
  - Meaning: Registry-derived extent, not manual size settings


- Each component has integer `x`, `y` (default 0) and a declared rectangle. A `custom` component specifies `kind` (`graphic`, `indicator`, `port`, `text`, `table`, `card`, `media`). Predefined Panels use their selected type without a `kind` field. `graphic`, `indicator` and `port` use native artwork dimensions; do not supply a different width or height. Other kinds require positive integer `width` and `height`. `icon` selects a bundled graphic; `port_id` selects an Ethernet definition, `graphic_style` and `orientation` select artwork. Text supports `text`, `entity` and `color`; an entity, when supplied, determines the displayed text. Indicators support an entity, exact raw color mapping and conditional `rules`; unmatched values fall back to `color` or #999999. For a static graphic, `colors` maps actual CSS variables of the selected SVG to colors. Unknown variables are rejected. A custom component may also set `background_color`, `border_color` (1 px outline for non-indicator components; native border color only for indicators with a built-in border), `visible` (false hides content without changing allocation) and `opacity` (0–1). An empty Panel without content or children is invalid. Derived width is 1–1632 px and derived height is 1–672 px. Positions are measured from the top-left origin; each child must fit within the derived extent. Overlap requires custom CSS on the containing definition. Kind-specific fields are validated. Parent layout checks use declared bounds; see dimensions.
- Custom component field applicability:
  - Common fields: `kind`, `x`, `y`, `width`, `height`, `background_color`, `border_color`, `opacity`, `visible`, `color`.
  - `kind: table`: `html`, `bindings`, `css`.
  - `kind: card`: `config`.
  - `kind: media`: `source`, `media_type`, `fit`, `horizontal_alignment`, `vertical_alignment`, `alt`, `autoplay`, `loop`, `muted`, `controls`.
  - `kind: graphic`: `icon`, `colors`; variable names must be supported by the selected SVG.
  - `kind: indicator`: `icon`, `entity`, `colors`, `rules`; `icon` must be a standardized `generic-status-` indicator; `colors` maps literal state keys to colors; `border_color` affects the existing native border only, never an additional slot outline.
  - `kind: text`: `entity`, `text`.
  - `kind: port`: `port_id`, `port_number`, `orientation`, `graphic_style`.
  - Validation: Irrelevant fields and irrelevant alternate fields rejected. Existing type-specific and alternate restrictions still apply.
- Placement validation:
  - Overlap: Rejected between direct components, nested Panels and a predefined Cluster's grid rectangle unless containing definition declares `css` or `css_file`.
  - Touching edges: Allowed.
- Render lifecycle:
  - Unavailable or deleted component: Error instead of previous display; PST events cannot restore stale data.
  - Delayed external stylesheet response: Applied only to its current render.


### Table (`panel_table_`)

- In addition to the common component geometry, supply `html` (required, up to 65,536 characters), optionally `css` (up to 65,536 characters, default empty), and optionally `bindings` (mapping of up to 128 named live values, default empty).

```yaml
- width: 170
  height: 100
  css: |
    table { width: 100%; border-collapse: collapse; font-size: 12px; }
    td { padding-bottom: 3px; }
    .reading { text-align: right; font-weight: bold; }
  html: |
    <table>
      <tr><th colspan="2">Status</th></tr>
      <tr><td>Sun</td><td class="reading" data-color="sun">{{sun}}</td></tr>
      <tr><td>System</td><td><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background-color:#00CC66"></span></td></tr>
    </table>
  bindings:
    sun:
      entity: sun.sun
      colors:
        above_horizon: '#00CC66'
        below_horizon: '#999999'
      fallback_color: '#999999'
```

- Binding keys are lowercase ASCII letters, numbers and underscores, start with a letter, and contain at most 64 characters. `entity` is a HA entity ID or `entity_id:attribute_name`. `{{key}}` inserts a binding's live value into HTML text nodes, not attributes or markup. Updates use the current HA state object; they do not rebuild the table. Missing, inaccessible or unavailable values display an unavailable/unknown state rather than a fabricated reading. Entity values are always inserted as plain text. `data-color="key"` and `data-background="key"` apply foreground or background color, respectively, using first matching conditional `rules`, then the binding's exact raw string-value `colors` map (up to 128 entries, six-digit hex colors). Unmatched values use `fallback_color`, default `#999999`. These are display bindings, not Jinja templates or JavaScript expressions.
- Binding and state-map keys: Literal strings; structural-looking and alternate-shaped keys are not interpreted as configuration fields.
- Permission handling:
  - Primary and alternate entity IDs: Filtered independently.
  - Binding with readable alternate but denied primary: Retained; primary displays unavailable.
  - No readable binding entity: Omitted unless a rule list remains; retained unbound rule references cannot match.

#### HTML and CSS

- Use table elements (`table`, `caption`, `colgroup`, `col`, `thead`, `tbody`, `tfoot`, `tr`, `th`, `td`), merged cells (`colspan`, `rowspan`), and common text/formatting elements (`div`, `span`, `p`, `br`, `b`, `strong`, `i`, `em`, `small`, `sub`, `sup`, `u`, `s`, `code`). The renderer preserves supported class, ID, title, aria-label, scope and span attributes. Use inline `style` or ordinary stylesheet rules in the `css` field; selectors are scoped to that individual component. Supported declarations cover color, background-color, borders, spacing, dimensions, fonts, line height, alignment, text formatting, table layout, display, opacity, box shadow and overflow handling. Theme color variables can be used in supported declarations. Stylesheets do not accept at-rules or externally loaded styles. Unsupported elements, executable code, event attributes, arbitrary HTML/SVG, external resources in CSS and positioning rules are not rendered. Use the dedicated Card or Media panel for interactive or external media content.

- Use `<ha-icon icon="mdi:server"></ha-icon>` for an MDI icon, or `<rcs-icon icon="rackcardstudio:connector-usb-c"></rcs-icon>` for a bundled RackCardStudio SVG. RackCardStudio icons retain their native dimensions. They are static icon representations; active Ethernet Port graphics are configured using a switch Cluster or a custom Panel `port` component.
- VLAN inheritance for `kind: port`: Containing Unit’s VLAN map applies through every nested Panel; a standalone Panel uses the ordinary unassigned VLAN color.

### Card (`panel_card_`)

- Each component contains `config`, a standard HA card configuration mapping with a required `type`.

```yaml
- width: 230
  height: 148
  config:
    type: markdown
    content: |
      **Equipment information**

      Native Home Assistant card.
```

- The HA card helper creates the card, and the Panel supplies the current `hass` object on state changes. The card's configuration, native styling, theme, and normal interaction handling remain intact. The Panel controls the outer component rectangle; it does not remove an embedded card's own background, border, padding or controls. Cards and their own stack configurations must be sized appropriately for the available area. A card with a larger intrinsic or minimum size may be clipped. Custom cards must already be installed and registered in HA. Use the card's own sizing and layout settings when needed.

### Media (`panel_media_`)

- Field: `source`
  - Required: Yes
  - Default: —
  - Accepted values: Absolute HA path such as `/local/logo.png`, or HTTP(S) URL, up to 4096 characters
- Field: `media_type`
  - Required: No
  - Default: `image`
  - Accepted values: `image`, `video`
- Field: `fit`
  - Required: No
  - Default: `contain`
  - Accepted values: `contain`, `cover`, `stretch`
- Field: `horizontal_alignment`
  - Required: No
  - Default: `center`
  - Accepted values: `left`, `center`, `right`
- Field: `vertical_alignment`
  - Required: No
  - Default: `center`
  - Accepted values: `top`, `center`, `bottom`
- Field: `alt`
  - Required: No
  - Default: Empty
  - Accepted values: Accessible plain-text description, shared 512-character description limit
- Field: `autoplay`
  - Required: No
  - Default: `true`
  - Accepted values: Video: begin playback automatically where browser permits
- Field: `loop`
  - Required: No
  - Default: `true`
  - Accepted values: Video: repeat after playback ends
- Field: `muted`
  - Required: No
  - Default: `true`
  - Accepted values: Video: mute audio initially
- Field: `controls`
  - Required: No
  - Default: `false`
  - Accepted values: Video: show native controls


- Image formats: PNG, JPG/JPEG, GIF, SVG and WebP (including browser-supported animated formats). Video formats: MP4 and WebM. The source path must have a corresponding file extension; query strings and fragments are permitted. Use `media_type: video` for a video source. File contents and codecs must be supported by the browser; browser autoplay, mixed-content, authorization and remote-host policies still apply. For your own local media, place files in `/config/www/` and use their `/local/` URLs. Do not store user media in the integration directory, which Marketplace may replace during updates. Never include credentials, private access tokens or other secrets in panel content. Remote media is requested directly by the viewing browser.

- `contain`: keep proportions, show the whole image or video, and leave unused space if necessary.
- `cover`: keep proportions and fill the allocated rectangle, cropping as necessary.
- `stretch`: fill the rectangle without preserving proportions.

```yaml
- width: 170
  height: 148
  source: /local/equipment-demo.mp4
  media_type: video
  fit: contain
  horizontal_alignment: center
  vertical_alignment: center
  autoplay: true
  loop: true
  muted: true
  controls: false
```


### Examples and registry operations

- Predefined Panel examples, dashboard YAML and custom layout and PST example. Use `update`, `replace`, `delete`, `query`, `backup` and `export_component` as described in registry operations. A supplied components list replaces the previous list; removal or type change requires destructive confirmation as appropriate. References are validated and cycles are rejected. The user must verify rendered custom CSS. Embedded HA cards operate with the viewer's own HA context. Do not include secrets in authored markup, scripts or card configuration.

#### Binding and media edge conditions

- An absent binding, missing entity or missing/null attribute displays the translated unavailable label. An explicitly read `unknown` or `unavailable` string displays that translated state. A named attribute is read independently of parent state. Object and array attributes display JSON; other values display their string form. The exact supported inline and stylesheet declarations are `color`, `background-color`, `border`, `border-top`, `border-right`, `border-bottom`, `border-left`, `border-color`, `border-width`, `border-style`, `border-radius`, `border-collapse`, `border-spacing`, `padding`, `padding-top`, `padding-right`, `padding-bottom`, `padding-left`, `margin`, `margin-top`, `margin-right`, `margin-bottom`, `margin-left`, `font-family`, `font-size`, `font-weight`, `font-style`, `line-height`, `letter-spacing`, `text-align`, `vertical-align`, `text-decoration`, `text-overflow`, `white-space`, `overflow`, `overflow-wrap`, `word-break`, `width`, `min-width`, `max-width`, `height`, `min-height`, `max-height`, `table-layout`, `display`, `box-sizing`, `opacity`, `box-shadow`, `text-transform`, `font-variant-numeric`, `font-variant`, `font-stretch`. Values containing backslashes, `@`, `url(`, `image(` or `expression(` are not applied. Media source URLs exclude credentials, control characters, whitespace and backslashes; extensions are case-insensitive.


### Exact record field specifications

#### Common record properties

- `panel_name`
  - Type: string
  - Required: Yes
  - Format: `"name"`
- `panel_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"table"`, `"card"`, `"media"`, `"custom"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `background_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"(?:transparent|#[0-9A-Fa-f]{6})"`
- `css`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `""`
  - Maximum length: 65536
- `css_file`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `""`
  - Maximum length: 2048
- `panels`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 128
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `panel_id`
        - Type: string
        - Required: Yes
        - Maximum length: 128
      - `x`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `y`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671
- `actions`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 128
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `action`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"select_state"`
        - Accepted values: `"none"`, `"select_state"`, `"javascript"`
      - `id`, `primary`, `secondary`
        - Type: string
        - Required: No; conditional rules may apply
        - Maximum length: 64
        - Full-match pattern: `"[a-z0-9]+"`
      - `script`
        - Type: string
        - Required: No; conditional rules may apply
        - Maximum length: 2048
      - `states`
        - Type: array
        - Required: No; conditional rules may apply
        - Maximum length: 128
        - Array item:
          - Type: string
          - Maximum length: 64
          - Full-match pattern: `"[a-z0-9]+"`
      - `trigger`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"custom"`
        - Accepted values: `"tap"`, `"double_tap"`, `"hold"`, `"custom"`
- `default_action_id`
  - Type: string
  - Required: No; conditional rules may apply
  - Maximum length: 64
  - Full-match pattern: `"[a-z0-9]+"`
- `action_counter`
  - Type: integer
  - Default: `0`
  - Minimum: 0
  - Maximum: 2147483647
  - Input: Registry-managed; omit when authoring a definition
- `layout_width`
  - Type: integer
  - Default: `0`
  - Minimum: 0
  - Maximum: 1632
  - Input: Registry-managed; omit when authoring a definition
- `layout_height`
  - Type: integer
  - Default: `0`
  - Minimum: 0
  - Maximum: 672
  - Input: Registry-managed; omit when authoring a definition

#### Type `table`

- `components`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Minimum length: 0
  - Maximum length: 64
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `bindings`
        - Type: object
        - Required: No; conditional rules may apply
        - Default: `{}`
        - Maximum length: 128
        - Other keys: Allowed, with the value specification below
        - Additional mapping value:
          - Type: object
          - Other keys: Rejected
          - Fields:
            - `colors`
              - Type: object
              - Required: No; conditional rules may apply
              - Default: `{}`
              - Maximum length: 128
              - Other keys: Allowed, with the value specification below
              - Additional mapping value:
                - Type: string
                - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
            - `entity`
              - Type: string
              - Required: Yes
              - Maximum length: 512
              - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
            - `fallback_color`
              - Type: string
              - Required: No; conditional rules may apply
              - Default: `"#999999"`
              - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
      - `css`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Maximum length: 65536
      - `height`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 672
      - `html`
        - Type: string
        - Required: Yes
        - Minimum length: 1
        - Maximum length: 65536
      - `width`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 1632
      - `x`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `y`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671

#### Type `card`

- `components`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Minimum length: 0
  - Maximum length: 64
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `config`
        - Type: object
        - Required: Yes
        - Minimum length: 1
      - `height`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 672
      - `width`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 1632
      - `x`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `y`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671

#### Type `media`

- `components`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Minimum length: 0
  - Maximum length: 64
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `alt`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Format: `"description"`
      - `autoplay`, `loop`, `muted`
        - Type: boolean
        - Required: No; conditional rules may apply
        - Default: `true`
      - `controls`
        - Type: boolean
        - Required: No; conditional rules may apply
        - Default: `false`
      - `fit`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"contain"`
        - Accepted values: `"contain"`, `"cover"`, `"stretch"`
      - `height`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 672
      - `horizontal_alignment`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"center"`
        - Accepted values: `"left"`, `"center"`, `"right"`
      - `media_type`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"image"`
        - Accepted values: `"image"`, `"video"`
      - `source`
        - Type: string
        - Required: Yes
        - Minimum length: 1
        - Maximum length: 4096
      - `vertical_alignment`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"center"`
        - Accepted values: `"top"`, `"center"`, `"bottom"`
      - `width`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 1632
      - `x`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `y`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671

#### Type `custom`

- `components`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 128
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `alt`
        - Type: string
        - Required: No; conditional rules may apply
        - Format: `"description"`
      - `autoplay`, `controls`, `loop`, `muted`, `visible`
        - Type: boolean
        - Required: No; conditional rules may apply
      - `background_color`, `border_color`, `color`
        - Type: string
        - Required: No; conditional rules may apply
        - Full-match pattern: `"(?:transparent|#[0-9A-Fa-f]{6})"`
      - `bindings`
        - Type: object
        - Required: No; conditional rules may apply
        - Maximum length: 128
        - Other keys: Allowed, with the value specification below
        - Additional mapping value:
          - Type: object
          - Other keys: Rejected
          - Fields:
            - `colors`
              - Type: object
              - Required: No; conditional rules may apply
              - Default: `{}`
              - Maximum length: 128
              - Other keys: Allowed, with the value specification below
              - Additional mapping value:
                - Type: string
                - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
            - `entity`
              - Type: string
              - Required: Yes
              - Maximum length: 512
              - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
            - `fallback_color`
              - Type: string
              - Required: No; conditional rules may apply
              - Default: `"#999999"`
              - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
      - `colors`
        - Type: object
        - Required: No; conditional rules may apply
        - Other keys: Allowed, with the value specification below
        - Additional mapping value:
          - Type: string
          - Full-match pattern: `"(?:transparent|#[0-9A-Fa-f]{6})"`
      - `config`
        - Type: object
        - Required: No; conditional rules may apply
        - Minimum length: 1
      - `css`
        - Type: string
        - Required: No; conditional rules may apply
        - Maximum length: 65536
      - `entity`
        - Type: string
        - Required: No; conditional rules may apply
        - Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"`
      - `fit`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"contain"`, `"cover"`, `"stretch"`
      - `graphic_style`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"integrated"`, `"status_free"`
      - `height`
        - Type: integer
        - Required: No; conditional rules may apply
        - Minimum: 1
        - Maximum: 672
      - `horizontal_alignment`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"left"`, `"center"`, `"right"`
      - `html`
        - Type: string
        - Required: No; conditional rules may apply
        - Minimum length: 1
        - Maximum length: 65536
      - `icon`, `port_id`
        - Type: string
        - Required: No; conditional rules may apply
        - Maximum length: 128
      - `kind`
        - Type: string
        - Required: Yes
        - Accepted values: `"table"`, `"media"`, `"card"`, `"graphic"`, `"indicator"`, `"text"`, `"port"`
      - `media_type`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"image"`, `"video"`
      - `opacity`
        - Type: number
        - Required: No; conditional rules may apply
        - Minimum: 0
        - Maximum: 1
      - `orientation`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"above"`, `"below"`
      - `port_number`
        - Type: integer
        - Required: No; conditional rules may apply
        - Minimum: 1
        - Maximum: 999
      - `source`
        - Type: string
        - Required: No; conditional rules may apply
        - Minimum length: 1
        - Maximum length: 4096
      - `text`
        - Type: string
        - Required: No; conditional rules may apply
        - Maximum length: 2048
      - `vertical_alignment`
        - Type: string
        - Required: No; conditional rules may apply
        - Accepted values: `"top"`, `"center"`, `"bottom"`
      - `width`
        - Type: integer
        - Required: No; conditional rules may apply
        - Minimum: 1
        - Maximum: 1632
      - `x`
        - Type: integer
        - Required: No; conditional rules may apply
        - Minimum: 0
        - Maximum: 1631
      - `y`
        - Type: integer
        - Required: No; conditional rules may apply
        - Minimum: 0
        - Maximum: 671


## Unit Cards

- A Unit is a front-facing physical representation, not an inventory record. Create a separate Unit if you want to represent the back of equipment. Configure Units using the registry YAML actions; the dashboard selects a `unit_id`. No separate Unit editor is required.

- Type: `equip` (default)
  - ID prefix: `unit_equip_`
  - Size: 1–4U
  - Content: Clusters
- Type: `shelf`
  - ID prefix: `unit_shelf_`
  - Size: 1–4U
  - Content: Clusters above a shelf
- Type: `blank`
  - ID prefix: `unit_blank_`
  - Size: 1–4U
  - Content: Vented or solid face
- Type: `cable`
  - ID prefix: `unit_cable_`
  - Size: 1–2U
  - Content: Brush, slot or D-Ring manager
- Type: `kvm`
  - ID prefix: `unit_kvm_`
  - Size: 1U
  - Content: Closed KVM drawer
- Type: `drawer`
  - ID prefix: `unit_drawer_`
  - Size: 1–4U
  - Content: Storage drawer


### Common fields

- Field: `unit_name`
  - Default: Required
  - Values: Unique name, 3–32 characters
- Field: `unit_type`
  - Default: `equip`
  - Values: Derived from action type
- Field: `description`
  - Default: Empty
  - Values: 0–2048 characters; LF preserved
- Field: `unit_size`
  - Default: 1
  - Values: Integer U count, by type
- Field: `bg_color`
  - Default: `#E7E8E3`
  - Values: Opaque six-digit hex; exposed background, holes and ridges
- Field: `rack_ears`
  - Default: `auto`
  - Values: `auto`, compatible visible ear pair, `none` where permitted, or `invisible` for Equipment Units
- Field: `screw_pairs`
  - Default: All enabled
  - Values: Boolean array matching the selected ear pair


- `unit_id` is allocated by the registry. The equipment body is 1632 px wide and 168 px per U. Visible mounting ears add 84 px on each side when displayed standalone; installed Units align within the 1824 px rack width. No screws are drawn on a standalone Unit. A rack supplies the installed background, screw type and steel color.

- Size: 1U
  - Ear options: `1u-2hole`, `1u-3hole`
  - Default: `1u-2hole`
  - Screw pairs: 2 or 3
- Size: 2U
  - Ear options: `2u-4hole`
  - Default: `2u-4hole`
  - Screw pairs: 4
- Size: 3U
  - Ear options: `3u-6hole`
  - Default: `3u-6hole`
  - Screw pairs: 6
- Size: 4U
  - Ear options: `4u-8hole`
  - Default: `4u-8hole`
  - Screw pairs: 8


- `none` is allowed for Equipment and Shelf Units displayed independently, but does not permit rack placement. `invisible` is available only for Equipment Units and permits rack placement without drawing ears, mounting holes or screws on the equipment. The rack posts and their unused mounting holes remain visible. Suitable physical support must be provided underneath the equipment. RackCardStudio does not validate the presence or suitability of this support; equipment placement remains the user's responsibility.

- Screw pairs run top to bottom, irrespective of rack numbering. Each true value draws a screw on both visible ears when mounted. An omitted or empty array defaults to all pairs enabled for visible ears; `none` and `invisible` have no screw pairs.

### Equipment

- Field: `face_color`
  - Default: `#000000`
  - Options: Six-digit hex
- Field: `ear_color`
  - Default: `#000000`
  - Options: Six-digit hex
- Field: `perimeter`
  - Default: true
  - Options: Boolean; false removes all perimeter allocation
- Field: `show_border`
  - Default: true
  - Options: Boolean
- Field: `border_color`
  - Default: `#999999`
  - Options: Six-digit hex
- Field: `border_width`
  - Default: 1
  - Options: 0–2 px
- Field: `border_radius`
  - Default: 2
  - Options: 0–4 px
- Field: `padding_inside`
  - Default: 2
  - Options: 0–5 px
- Field: `padding_outside`
  - Default: 2
  - Options: 0–5 px


- When enabled, the perimeter allocation is exactly 5 px per side, including border and padding. The usable body is 1622 × (168U − 10) px. A hidden border retains its allocated space. With visible mounting ears, the equipment face extends to the side edges and omits the side borders so the ears appear attached. Without visible ears, the configured side borders and padding remain visible. When `perimeter: false`, the usable body is 1632 × 168U; no border or padding is reserved.

- Only Equipment `border_color` supports PST alternates. Faceplate, background and ear colors remain static; the Equipment ear color is independent of its faceplate. Other Unit types have no alternate properties. See PST controls.

### Shelves

- A Shelf Unit represents the shelf itself. It can contain Clusters, but cannot contain a separate Unit Card or a nested equipment Unit. Shelves have no border or padding. `shelf_thickness` defaults to 5 px and accepts integers 3–20. The shelf extends across the body and any ears, uses `ear_color` (default `#000000`) and is measured upward from the actual bottom. The exposed background is `bg_color`. The usable content width is 1632 px and height is 168U minus the shelf thickness.

### Component placement (equipment and shelf)

- `clusters` is a list of up to 128 entries with `cluster_id`, `horizontal_offset` and `vertical_offset` (zero). Clusters occupy the full available Unit height and must match `unit_size`. Their total widths include any enabled Cluster perimeters. The Unit rejects overlapping or out-of-bounds placements. Panels belong inside Clusters or other Panels. Each Cluster has at most one owning Unit; placement derives `parent_unit_id`. Detaching does not delete the definition.

- Optional `assign_vlan_colors` defaults to true; `vlans` defaults to an empty list. Each VLAN has an integer `id` (1–4094), optional `name` (up to 64 characters) and hex `color` (default `#CCCCCC`). Up to 30 unique IDs and colors are accepted; a nonempty list includes VLAN 1. No VLAN inventory or physical connection tracking is performed. These settings only color active port graphics.

### Blank panels

- `blank_style`: `vented` (default), `small_vent`, `solid`. `face_color` (default black) also controls the ears. `bg_color` controls perforations, ear holes and solid ridges. `ridge_thickness` is 1–4 px, default 2, applied symmetrically to the top and bottom of solid panels only. Vented panels repeat the original 96 × 168 px tile 17 times across and once per U vertically. No scaling, perimeter or child components. Ears are mandatory.


### Cable management

- `cable_manager_style`: `brush` (default), `slot_simple`, `slot_dense`, `dring_4`, `dring_4_solid`, `dring_5`, `dring_5_solid`. D-Ring styles use `strap_color` (default `#262A2E`), shared face/ear `face_color`, and `bg_color` for perforations (Rack BG when mounted). Solid versions have no perforations. D-Ring ears are fixed to `1u-2hole` or `2u-4hole` by size; `auto` selects the correct pair. `face_color` defaults to black and controls both the faceplate and ears. `highlight_color` defaults to `#93999F` and `notch_color` to `#C7C9CB`; they apply to slot managers. Brush bristles have fixed artwork. Ears are mandatory; the original full-size SVG is used without perimeter or child components.


### KVM and storage drawers

- Both use the original full-size SVG, without borders, padding or child components. `face_color` (default `#000000`) also sets ear metal; `bg_color` controls ear holes and is overridden by Rack BG when mounted. Ears are mandatory; screws are drawn only by the rack.

- Type: KVM
  - Field: `unit_size`
  - Default: 1
  - Allowed: 1 only
- Type: KVM
  - Field: `rack_ears`
  - Default: `auto`
  - Allowed: `auto`, `1u-2hole`
- Type: KVM
  - Field: `handle_color`
  - Default: `#963B40`
  - Allowed: Six-digit hex
- Type: KVM
  - Field: `eject_color`
  - Default: `#5B5D61`
  - Allowed: Six-digit hex
- Type: Drawer
  - Field: `unit_size`
  - Default: 1
  - Allowed: 1–4
- Type: Drawer
  - Field: `rack_ears`
  - Default: `auto`
  - Allowed: Compatible ear pair, no `none`
- Type: Drawer
  - Field: `lock_color`
  - Default: `#AEB8C2`
  - Allowed: Six-digit hex


- KVM controls and drawer locks are graphical only. Original highlights remain fixed. Drawer lock color is independent of Rack steel color.


### Create and display

```yaml
action: rackcardstudio.create
data:
  request_id: create-blank-01
  items:
    - category: units
      type: blank
      record:
        unit_name: Vented Cover
        unit_size: 2
        blank_style: small_vent
```

- Use the returned ID:

```yaml
type: custom:rackcardstudio-unit
unit_id: unit_blank_1
language: auto
```

- Language is optional (a BCP 47 language tag or `auto`). See the complete registry example, dashboard example, dimensions, rack reference and portable equipment sharing. Registry updates, replacements and type changes revalidate all affected layouts; detaching existing placements or changing Unit type requires destructive confirmation where applicable. No automatic cascade deletion.


### Exact record field specifications

#### Common record properties

- `unit_name`
  - Type: string
  - Required: Yes
  - Format: `"name"`
- `unit_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"equip"`, `"shelf"`, `"blank"`, `"cable"`, `"kvm"`, `"drawer"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `description`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `""`
  - Format: `"long_description"`
- `unit_size`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 4
- `bg_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#E7E8E3"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `rack_ears`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"auto"`
  - Accepted values: `"auto"`, `"none"`, `"invisible"`, `"1u-2hole"`, `"1u-3hole"`, `"2u-4hole"`, `"3u-6hole"`, `"4u-8hole"`
- `screw_pairs`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 8
  - Array item:
    - Type: boolean

#### Type `equip`

- `assign_vlan_colors`, `perimeter`, `show_border`
  - Type: boolean
  - Required: No; conditional rules may apply
  - Default: `true`
- `border_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#999999"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `border_radius`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `2`
  - Minimum: 0
  - Maximum: 4
- `border_width`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 0
  - Maximum: 2
- `clusters`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 128
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `cluster_id`
        - Type: string
        - Required: Yes
      - `horizontal_offset`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `vertical_offset`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671
- `ear_color`, `face_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `padding_inside`, `padding_outside`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `2`
  - Minimum: 0
  - Maximum: 5
- `vlans`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 30
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `color`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"#CCCCCC"`
        - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
      - `id`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 4094
      - `name`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Maximum length: 64
        - Format: `"description"`

#### Type `shelf`

- `assign_vlan_colors`
  - Type: boolean
  - Required: No; conditional rules may apply
  - Default: `true`
- `clusters`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 128
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `cluster_id`
        - Type: string
        - Required: Yes
      - `horizontal_offset`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 1631
      - `vertical_offset`
        - Type: integer
        - Required: No; conditional rules may apply
        - Default: `0`
        - Minimum: 0
        - Maximum: 671
- `ear_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `shelf_thickness`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `5`
  - Minimum: 3
  - Maximum: 20
- `vlans`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 30
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `color`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `"#CCCCCC"`
        - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
      - `id`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 4094
      - `name`
        - Type: string
        - Required: No; conditional rules may apply
        - Default: `""`
        - Maximum length: 64
        - Format: `"description"`

#### Type `blank`

- `blank_style`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"vented"`
  - Accepted values: `"vented"`, `"small_vent"`, `"solid"`
- `face_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `ridge_thickness`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `2`
  - Minimum: 1
  - Maximum: 4

#### Type `cable`

- `cable_manager_style`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"brush"`
  - Accepted values: `"brush"`, `"slot_simple"`, `"slot_dense"`, `"dring_4"`, `"dring_4_solid"`, `"dring_5"`, `"dring_5_solid"`
- `face_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `highlight_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#93999F"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `notch_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#C7C9CB"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `strap_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#262A2E"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `unit_size`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 2

#### Type `kvm`

- `eject_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#5B5D61"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `face_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `handle_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#963B40"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `unit_size`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `1`
  - Minimum: 1
  - Maximum: 1

#### Type `drawer`

- `face_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#000000"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `lock_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#AEB8C2"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`


## Rack Cards

- Rack Cards render a standard 19-inch rack as a fixed 1824 px wide front elevation, with 96 px left and right posts and a 1632 px equipment body area. Capacity is 1–42U. Side post SVGs repeat only within the usable U positions; horizontal frames are solid color. Rack types change the appearance, not the usable capacity.

- Type: `open`
  - ID prefix: `rack_open_`
  - Top: 0
  - Bottom: 0
  - Support: None
- Type: `bottom` (default)
  - ID prefix: `rack_bottom_`
  - Top: 0
  - Bottom: 192
  - Support: None
- Type: `both`
  - ID prefix: `rack_both_`
  - Top: 96
  - Bottom: 192
  - Support: None
- Type: `wall`
  - ID prefix: `rack_wall_`
  - Top: 96
  - Bottom: 96
  - Support: Four lag bolts on each horizontal frame
- Type: `wheels`
  - ID prefix: `rack_wheels_`
  - Top: 96
  - Bottom: 96
  - Support: Two 192 × 96 px casters below frame
- Type: `feet`
  - ID prefix: `rack_feet_`
  - Top: 96
  - Bottom: 96
  - Support: Two 192 × 96 px leveling feet below frame


- All dimensions are CSS pixels. Opening height is 168 × rack_size; total height adds the listed frames and 96 px for wheels or feet.


### Fields

- Field: `rack_name`
  - Default: Required
  - Values: Unique, 3–32 characters
- Field: `rack_type`
  - Default: `bottom`
  - Values: Derived from action type
- Field: `description`
  - Default: Empty
  - Values: 0–2048 characters
- Field: `rack_size`
  - Default: 6
  - Values: 1–42 integer U
- Field: `numbering_direction`
  - Default: `top_to_bottom`
  - Values: `top_to_bottom`, `bottom_to_top`
- Field: `show_u_numbers`
  - Default: true
  - Values: Boolean
- Field: `frame_color`
  - Default: `#70757A`
  - Values: Frame, post background and post metal
- Field: `steel_color`
  - Default: `#BFC5CA`
  - Values: All screws, lag bolts and metallic wheel/foot hardware
- Field: `bg_color`
  - Default: `#E7E8E3`
  - Values: Empty positions, exposed Unit background, post/ear/vent holes and ridges
- Field: `screw_type`
  - Default: `phillips`
  - Values: `hex`, `phillips`, `flat`
- Field: `wall_bolt_type`
  - Default: `washer`
  - Values: `hex`, `washer`, `phillips`; wall only
- Field: `caster_wheel_color`
  - Default: `#262A2E`
  - Values: Wheels only
- Field: `leveling_pad_color`
  - Default: `#262A2E`
  - Values: Feet only
- Field: `units`
  - Default: []
  - Values: Unit placements, up to 42


- Rack appearance is static; PST alternate properties are rejected. A displayed Rack provides a shared PST context for the contained components. All colors are opaque six-digit hex; transparency is not a Rack or Unit color option. Rack BG replaces only transparent Cluster and Panel backgrounds; explicit component colors remain. Unit face and ear metal colors remain independent. Ethernet graphic transparency naturally shows its component background. A single frame control colors the horizontal frames and post SVGs. The single steel control colors all metallic fasteners and support hardware.

### Placement

- When enabled, U numbers appear on both posts, vertically centered within every 168 px U. The bold 16 px numbers occupy the unobstructed outer portion of the 84 px ear area, mirrored left/right, with automatic black/white contrast against the ear metal (or rack frame for an empty slot or a Unit with invisible ears). They do not add to the rack width or cover holes and screws.

- Each `units` entry contains `unit_id` and `start_u`. `start_u` is the lowest numeric slot occupied, independent of visual numbering direction. A 2U Unit with `start_u: 2` occupies slots 2 and 3; top-to-bottom places slot 2 above 3, bottom-to-top places 3 above 2. Screws follow the physical top-to-bottom pair order of the Unit, not the numbering direction. Occupancy is derived from Unit size and prevents overlaps or overflow. Rack placement requires visible mounting ears or the Equipment Unit option `invisible`. See Unit mounting options for physical support requirements. One Unit definition can be installed in at most one Rack. Removing a placement does not delete the Unit.

```yaml
action: rackcardstudio.create
data:
  request_id: create-home-rack-01
  items:
    - category: racks
      type: bottom
      record:
        rack_name: Home Rack
        rack_size: 6
        units:
          - unit_id: unit_equip_1
            start_u: 1
```

- Use actual registry IDs. The entire batch is checked for layout and reference validity before commit. A Unit change that would invalidate an existing Rack is rejected. Removing placements or changing rack type requires confirmation where applicable.

```yaml
type: custom:rackcardstudio-rack
rack_id: rack_bottom_1
language: auto
```

- Use a panel dashboard view to maximize available width; the fixed-size card scrolls horizontally when needed, and the dashboard scrolls vertically. See complete example, dashboard, Unit Cards, and graphics.

- The 6U preview illustrates the linked registry example. Entity readings and the embedded Home Assistant card are simulated.


### Exact record field specifications

#### Common record properties

- `rack_name`
  - Type: string
  - Required: Yes
  - Format: `"name"`
- `rack_type`
  - Type: string
  - Required: Yes
  - Accepted values: `"open"`, `"bottom"`, `"both"`, `"wall"`, `"wheels"`, `"feet"`
  - Location: Selected by the create item type; record type, if supplied, must agree
- `description`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `""`
  - Format: `"long_description"`
- `rack_size`
  - Type: integer
  - Required: No; conditional rules may apply
  - Default: `6`
  - Minimum: 1
  - Maximum: 42
- `numbering_direction`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"top_to_bottom"`
  - Accepted values: `"top_to_bottom"`, `"bottom_to_top"`
- `show_u_numbers`
  - Type: boolean
  - Required: No; conditional rules may apply
  - Default: `true`
- `frame_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#70757A"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `steel_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#BFC5CA"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `bg_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#E7E8E3"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`
- `screw_type`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"phillips"`
  - Accepted values: `"hex"`, `"phillips"`, `"flat"`
- `units`
  - Type: array
  - Required: No; conditional rules may apply
  - Default: `[]`
  - Maximum length: 42
  - Array item:
    - Type: object
    - Other keys: Rejected
    - Fields:
      - `start_u`
        - Type: integer
        - Required: Yes
        - Minimum: 1
        - Maximum: 42
      - `unit_id`
        - Type: string
        - Required: Yes
- `wall_bolt_type`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"washer"`
  - Accepted values: `"hex"`, `"washer"`, `"phillips"`
- `caster_wheel_color`, `leveling_pad_color`
  - Type: string
  - Required: No; conditional rules may apply
  - Default: `"#262A2E"`
  - Full-match pattern: `"#[0-9A-Fa-f]{6}"`


## Standard graphics

- The 78 bundled SVG graphics are available within RackCardStudio using `rackcardstudio:<filename-without-svg>`. Use the native dimensions for card layout. No external icon integration is required. This namespace is not a general Home Assistant icon provider.

- Directory: `media/components/ethernet/`
  - Files: 8
- Directory: `media/components/connectors/`
  - Files: 11
- Directory: `media/indicators/rectangular/`
  - Files: 6
- Directory: `media/indicators/circular/`
  - Files: 12
- Directory: `media/rack/`
  - Files: 20
- Directory: `media/units/`
  - Files: 21


- The dimensions of Ethernet and passive connector graphics are in dimensional standards. Status-free Ethernet artwork is also used for passive RJ45/SFP connectors. DB9 with mounting screws uses `connector-db9-with-screws-above` / `below`. The screws have transparent surrounding space. Passive colors remain `--connector-bg` (#FFFFFF) and `--connector-outline` (#666666). Ethernet zone identifiers and original defaults are retained; see Ethernet graphics. The above/below jack shape is mirrored vertically; text and the 10 × 8 trunk symbol remain upright, and status LEDs retain their horizontal positions. The pill measures 38 × 21 with 2 px radius. The number has a 17 px visible-height target; the stacked speed value and unit have 8 px visible-height targets separated by 1 px. The indicators each measure 10 × 8 px.

- Size: XXS
  - Rectangle: 8 × 5
  - Circle: —
  - Circle with 1 px border: —
  - Circle with 2 px border: —
- Size: XS
  - Rectangle: 10 × 6
  - Circle: —
  - Circle with 1 px border: —
  - Circle with 2 px border: —
- Size: Small
  - Rectangle: 11 × 9
  - Circle: 9 × 9
  - Circle with 1 px border: 11 × 11
  - Circle with 2 px border: 13 × 13
- Size: Standard
  - Rectangle: 12 × 10
  - Circle: 10 × 10
  - Circle with 1 px border: 12 × 12
  - Circle with 2 px border: 14 × 14
- Size: Large
  - Rectangle: 13 × 11
  - Circle: 11 × 11
  - Circle with 1 px border: 13 × 13
  - Circle with 2 px border: 15 × 15
- Size: XLarge
  - Rectangle: 14 × 12
  - Circle: 12 × 12
  - Circle with 1 px border: 14 × 14
  - Circle with 2 px border: 16 × 16


- Names follow `generic-status-rectangle-xxs`, `generic-status-rectangle-xs`, and the existing small/standard/large/xlarge conventions (see actual filenames); circular borders use `-border-1px` and `-border-2px`. Color variables: `--generic-status-color` and `--generic-status-border-color`. Graphics must not be stretched. Original artwork license.

### Bundled graphic catalog

- The names below are the exact identifiers without the `rackcardstudio:` prefix. CSS variables apply to the corresponding artwork; defaults are the values embedded in the SVG.

- Identifier: `brush-panel-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--brush-border-color`: `#000000`
- Identifier: `brush-panel-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--brush-border-color`: `#000000`
- Identifier: `caster-wheel`
  - Width × height (px): 192 × 96
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`; `--caster-wheel-color`: `#262A2E`
- Identifier: `connector-db9-above`
  - Width × height (px): 62 × 30
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-db9-below`
  - Width × height (px): 62 × 30
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-db9-with-screws-above`
  - Width × height (px): 116 × 30
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-db9-with-screws-below`
  - Width × height (px): 116 × 30
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-a-above`
  - Width × height (px): 48 × 20
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-a-below`
  - Width × height (px): 48 × 20
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-c`
  - Width × height (px): 32 × 11
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-micro-b-above`
  - Width × height (px): 27 × 8
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-micro-b-below`
  - Width × height (px): 27 × 8
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-mini-b-above`
  - Width × height (px): 27 × 13
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `connector-usb-mini-b-below`
  - Width × height (px): 27 × 13
  - CSS variables and defaults: `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666`
- Identifier: `d-ring-velcro-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-5ring-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-5ring-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-5ring-solid-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-5ring-solid-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-solid-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `d-ring-velcro-solid-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E`
- Identifier: `ethernet-port-above-no-status`
  - Width × height (px): 52 × 42
  - CSS variables and defaults: `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`
- Identifier: `ethernet-port-above`
  - Width × height (px): 52 × 52
  - CSS variables and defaults: `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default`
- Identifier: `ethernet-port-below-no-status`
  - Width × height (px): 52 × 42
  - CSS variables and defaults: `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`
- Identifier: `ethernet-port-below`
  - Width × height (px): 52 × 52
  - CSS variables and defaults: `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default`
- Identifier: `ethernet-sfp-above-no-status`
  - Width × height (px): 62 × 44
  - CSS variables and defaults: `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`
- Identifier: `ethernet-sfp-above`
  - Width × height (px): 62 × 54
  - CSS variables and defaults: `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default`
- Identifier: `ethernet-sfp-below-no-status`
  - Width × height (px): 62 × 44
  - CSS variables and defaults: `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`
- Identifier: `ethernet-sfp-below`
  - Width × height (px): 62 × 54
  - CSS variables and defaults: `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default`
- Identifier: `generic-status-circle-large-border-1px`
  - Width × height (px): 13 × 13
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-large-border-2px`
  - Width × height (px): 15 × 15
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-large`
  - Width × height (px): 11 × 11
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-small-border-1px`
  - Width × height (px): 11 × 11
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-small-border-2px`
  - Width × height (px): 13 × 13
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-small`
  - Width × height (px): 9 × 9
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-standard-border-1px`
  - Width × height (px): 12 × 12
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-standard-border-2px`
  - Width × height (px): 14 × 14
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-standard`
  - Width × height (px): 10 × 10
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-xlarge-border-1px`
  - Width × height (px): 14 × 14
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-xlarge-border-2px`
  - Width × height (px): 16 × 16
  - CSS variables and defaults: `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999`
- Identifier: `generic-status-circle-xlarge`
  - Width × height (px): 12 × 12
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-rectangle-large`
  - Width × height (px): 13 × 11
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-rectangle-small`
  - Width × height (px): 11 × 9
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-rectangle-standard`
  - Width × height (px): 12 × 10
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-rectangle-xlarge`
  - Width × height (px): 14 × 12
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-rectangle-xs`
  - Width × height (px): 10 × 6
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `generic-status-rectangle-xxs`
  - Width × height (px): 8 × 5
  - CSS variables and defaults: `--generic-status-color`: `#999999`
- Identifier: `kvm-panel`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--kvm-bg-color`: `#000000`; `--kvm-eject-color`: `#5B5D61`; `--kvm-handle-color`: `#963B40`
- Identifier: `lag-bolt-hex`
  - Width × height (px): 48 × 48
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`
- Identifier: `lag-bolt-washer`
  - Width × height (px): 48 × 48
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`
- Identifier: `lag-screw-phillips`
  - Width × height (px): 48 × 48
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`
- Identifier: `leveling-foot`
  - Width × height (px): 192 × 96
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`; `--leveling-pad-color`: `#262A2E`
- Identifier: `rack-ear-left-1u-2hole`
  - Width × height (px): 84 × 168
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-left-1u-3hole`
  - Width × height (px): 84 × 168
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-left-2u-4hole`
  - Width × height (px): 84 × 336
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-left-3u-6hole`
  - Width × height (px): 84 × 504
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-left-4u-8hole`
  - Width × height (px): 84 × 672
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-right-1u-2hole`
  - Width × height (px): 84 × 168
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-right-1u-3hole`
  - Width × height (px): 84 × 168
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-right-2u-4hole`
  - Width × height (px): 84 × 336
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-right-3u-6hole`
  - Width × height (px): 84 × 504
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-ear-right-4u-8hole`
  - Width × height (px): 84 × 672
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-post-left-1u`
  - Width × height (px): 96 × 168
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-post-right-1u`
  - Width × height (px): 96 × 168
  - CSS variables and defaults: `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E`
- Identifier: `rack-screw-flat`
  - Width × height (px): 36 × 36
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`
- Identifier: `rack-screw-hex`
  - Width × height (px): 36 × 36
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`
- Identifier: `rack-screw-phillips`
  - Width × height (px): 36 × 36
  - CSS variables and defaults: `--bolt-head-color`: `#AEB8C2`
- Identifier: `slot-manager-dense-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB`
- Identifier: `slot-manager-dense-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB`
- Identifier: `slot-manager-simple-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB`
- Identifier: `slot-manager-simple-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB`
- Identifier: `storage-drawer-1u`
  - Width × height (px): 1632 × 168
  - CSS variables and defaults: `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2`
- Identifier: `storage-drawer-2u`
  - Width × height (px): 1632 × 336
  - CSS variables and defaults: `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2`
- Identifier: `storage-drawer-3u`
  - Width × height (px): 1632 × 504
  - CSS variables and defaults: `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2`
- Identifier: `storage-drawer-4u`
  - Width × height (px): 1632 × 672
  - CSS variables and defaults: `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2`
- Identifier: `vented-panel-tile-normal-1u`
  - Width × height (px): 96 × 168
  - CSS variables and defaults: `--vent-panel-bg`: `#000000`; `--vent-panel-hole`: `#E7E8E3`
- Identifier: `vented-panel-tile-small-1u`
  - Width × height (px): 96 × 168
  - CSS variables and defaults: `--vent-panel-bg`: `#000000`; `--vent-panel-hole`: `#E7E8E3`


## Rack and Unit graphics

- Original SVG assets are stored under `media/` and exposed by the project-local SVG bundle. Documentation images are scaled for readability; runtime dimensions remain fixed.



- Graphic: `rack-post-{left,right}-1u`
  - Native dimensions: 96 × 168
  - Color variables: `--rack-metal-color`, `--rack-hole-color`
- Graphic: `rack-ear-{left,right}-*`
  - Native dimensions: 84 × 168U
  - Color variables: Same variables, independently scoped
- Graphic: `rack-screw-{hex,phillips,flat}`
  - Native dimensions: 36 × 36
  - Color variables: `--bolt-head-color`
- Graphic: `lag-bolt-hex`, `lag-bolt-washer`, `lag-screw-phillips`
  - Native dimensions: 48 × 48
  - Color variables: `--bolt-head-color`
- Graphic: `caster-wheel`
  - Native dimensions: 192 × 96
  - Color variables: `--bolt-head-color`, `--caster-wheel-color`
- Graphic: `leveling-foot`
  - Native dimensions: 192 × 96
  - Color variables: `--bolt-head-color`, `--leveling-pad-color`
- Graphic: `brush-panel-{1,2}u`
  - Native dimensions: 1632 × 168U
  - Color variables: `--brush-border-color`
- Graphic: `slot-manager-{simple,dense}-{1,2}u`
  - Native dimensions: 1632 × 168U
  - Color variables: `--cable-manager-bg`, `--cable-manager-highlight`, `--cable-manager-notch`
- Graphic: `vented-panel-tile-{normal,small}-1u`
  - Native dimensions: 96 × 168
  - Color variables: `--vent-panel-bg`, `--vent-panel-hole`
- Graphic: `kvm-panel`
  - Native dimensions: 1632 × 168
  - Color variables: `--kvm-bg-color`, `--kvm-handle-color`, `--kvm-eject-color`
- Graphic: `storage-drawer-{1,2,3,4}u`
  - Native dimensions: 1632 × 168U
  - Color variables: `--drawer-bg-color`, `--drawer-lock-color`
- Graphic: `d-ring-velcro*`
  - Native dimensions: 1632 × 168U
  - Color variables: `--d-ring-bg-color`, `--d-ring-strap-color`, `--d-ring-hole-color` (perforated versions)



- Runtime values come from the Unit and Rack registry fields rather than the raw SVG fallbacks. The mounting ear pair aligns against the equipment body and overlays the post; holes are centered at 24, 84 (three-hole 1U only), and 144 px from each U top. The post SVGs are repeated only within usable U slots. All mounting screws are rendered by the Rack, according to the Unit's enabled pairs. Wall mounting uses the larger lag bolts.


## Panel actions

- A Panel's appearance is ordinary content and CSS. Actions are independent of its appearance. There is no separate State Selector card.

```yaml
actions:
  - id: action01
    trigger: tap
    action: select_state
    primary: jetstreamts1600
    secondary: statuspoebutton
    states: [poe, default]
default_action_id: action01
```

- Omitted action IDs are assigned on creation (`action01`, etc.). The Panel ID + action ID is unique; `default_action_id` identifies the default action, not a PST state. Preserve existing action IDs on edits; portable import allocates new Panel identities. Every action has an independent sequence. Native triggers: `tap`, `double_tap`, `hold`, and `custom` (script-dispatched). A native gesture may have one action per Panel; custom actions have distinct IDs. Tap and double-tap arbitration uses a 500 ms interval; holds are 550 ms. Movement can cancel a hold. A nested Panel handling a matching gesture takes precedence over its ancestor. `select_state` requires `primary`, `secondary` and a nonempty `states` list of lowercase alphanumeric tokens. `javascript` requires an explicit `/local/...js` script; `none` performs no operation.


- Native gesture arbitration:
  - Tap without matching double-tap action: Immediate.
  - Tap with matching double-tap action: Wait 500 ms for a second click on the same targets.
  - Recognized double-tap: Execute only the double-tap action; native browser double-click events do not separately execute actions.
  - Single click when only double-tap is configured: No action.
  - Hold recognition: 550 ms.
  - Hold movement cancellation: More than 10 px.
  - Recognized hold: Cancel pending tap/double-tap and suppress the associated click.
  - Nested routing: Innermost Panel with the matching gesture.
- Action-list update:
  - Omitted `default_action_id`: Preserve if still present; otherwise select first remaining action or remove when empty.
  - Explicit invalid default: Rejected.


## PST controls

- PST means Primary, Secondary and Tertiary control identifiers. P/S identify a logical controller group and T identifies a display state. The recommended (not mandatory) convention is P = equipment model or logical group (e.g. `jetstreamts1600`), S = controller/function (`statuspoebutton`), T = state (`poe`). Each is one token of 1–64 lowercase ASCII letters and digits. Use distinct P/S groups for independent equipment, or deliberately share them. They are not rack positions or registry IDs. Users maintain their PST namespace throughout the rack.

- Define a primary property normally, then optionally `alternate_state_P_S_T_property` on the same component definition. For example:

```yaml
entity: sensor.port_speed
alternate_state_jetstreamts1600_statuspoebutton_poe_entity: sensor.port_poe
```

- A Panel action emits one P/S/T selection. Each action maintains its own independent sequence and cycles in list order. All sequences start before the first entry and all components use their primary definitions on rack load. There is no persistence. A different standalone component identity starts a fresh context; same-identity refresh retains it, and nested components inherit the containing context. A deleted or unavailable view cannot render until freshly authorized. On activation the last relevant controller group takes precedence for the component: unrelated groups do not affect it. If its selected T has no matching alternate, the primary definition is used. The reserved T token `default` explicitly restores primary definitions and cannot be used to define an alternate property. Including `default` in a sequence is optional.

- Example sequence: `[poe, default]` starts with the primary (speed) display, first press selects PoE, second restores speed. Multiple selectors sharing P/S can have different sequences and independent positions. Single-state sequences select that state directly.

- Alternate properties may change supported entity bindings, colors, text and indicator/blink settings while preserving fixed allocations. Only image media in a Panel may replace its source; standardized graphics, indicators, connectors and ports keep their primary graphic identity. An Equipment Unit supports only `border_color`; `face_color`, `bg_color` and `ear_color` are static. Other Unit types and all Rack types reject alternate properties. A Rack still supplies a shared PST context for its contents. Geometry, placement, perimeter on/off, CSS, dimensions and border thickness are not alternate properties. Missing alternate properties retain primary values. Do not use alternate states to modify the layout. More advanced priorities, timed states and controller dependencies belong to user JavaScript. Examples.


### Alternate property validation

- Key: `alternate_state_P_S_T_property`.
  - Location: Same mapping as the corresponding primary field.
  - P/S/T: Lowercase ASCII alphanumeric tokens, 1–64 characters each.
  - T restriction: `default` cannot define an alternate property.
  - Value: Same type and validation as the primary field.
  - Validation: Primary field must be supported in that mapping; configure only fields applicable to the component kind.
- Ethernet definition:
  - Eligible top-level properties: `entities`, `entity_units`, `default_colors`, `zone_overrides`, `pill_labels`, `blink_enabled`, `blink_timing`.
  - Eligible nested properties where defined: `entity`, `color_entity`, `percentage_entity`, `background_entity`, `alternate_color_entity`, `color`, `text`, `percentage`, `background`, `steps`, `alternate_steps`, `cycles`, `alternate_cycles`, `rate`, `alternate_color`, `rules` (entire list only).
- Cluster:
  - Eligible top-level properties: `background_color`, `border_color`.
  - Passive port properties: `outline`, `bg`.
  - Indicator-row properties: `border_color`.
  - Alternate `icon` and information-area image `source`: Rejected.
- Panel:
  - Eligible top-level property: `background_color`.
  - Applicable component and binding properties: `entity`, `text`, `color`, `colors`, `background_color`, `border_color`, `opacity`, `visible`, `fallback_color`, `rules` (entire list only).
  - Image alternate property: `alternate_state_P_S_T_source`.
    - Location: Media Panel component or custom Panel component with `kind: media` and `media_type: image` (default `image`).
    - Type: String.
    - Required: No.
    - Validation: Same source URL and image extension rules as the primary image.
    - Dimensions: Identical intrinsic width and height to the primary image, independent of allocated component size.
    - Processing: Browser decodes both files before replacing the primary image.
    - Matching dimensions: Alternate image is displayed in the existing allocation.
    - Different dimensions or alternate load failure: Primary image remains displayed; browser console warning.
    - Primary load failure: Usual media error.
    - Default state: Primary image restored.
    - Video source or non-media component source: Rejected.
  - Alternate `icon`: Rejected for every standardized graphic and indicator; supported color properties remain available.
- Equipment Unit:
  - Eligible property: `border_color` only.
- Other Units and Racks:
  - Eligible properties: None.
- Unsupported alternate properties: Geometry, identifier fields, action definitions and layout controls.

- Example: Custom Panel image component.
  - Requirement: Both source images have identical intrinsic width and height.

```yaml
kind: media
width: 120
height: 30
source: /local/equipment-speed.png
alternate_state_demo_mode_poe_source: /local/equipment-poe.png
```

## Custom CSS

- Cluster and Panel definitions accept `css` (inline string) and `css_file` (local `/local/...css` URL). When both are supplied, file styles precede inline styles. CSS is applied within each card's shadow root; child cards have separate roots. No graphical custom-layout builder is provided. Build with registry actions and optionally use the existing predefined layouts.

- Declare the occupied component rectangles (`x`, `y`, `width`, `height`) and nested Panel positions first. CSS may arrange them within the derived extent, for example using class selectors, Grid, Flexbox or absolute positioning. The default positions are inline styles; use a targeted `!important` rule to override a position when needed. Custom styles can target `.panel-content`, `.panel-component`, `.nested-panel` and the Cluster's `.cluster`, `.outer`, `.port-stack`, `.label`, `.information-area` and `.panel-layer`. Do not target or resize native graphics, transform a card to a different scale, modify its fixed height, escape the boundary, or hide overflow to disguise an invalid layout. `@import`, shadow-boundary selectors, and obvious inline scaling declarations are rejected. External CSS is loaded when displayed and cannot be fully checked on acceptance. Do not include secrets in styles or use untrusted scripts.

```yaml
css: |
  .panel-content { color: #FFFFFF; }
  .panel-component { text-align: center; }
```

- Custom layout example. Registry checks known structure and bounds before committing. CSS layout engines, fonts, external image dimensions and embedded cards can vary; test your own result. There is no continuous validation after acceptance. Custom CSS cannot change native port or indicator dimensions. The user is responsible for the occupied dimensions of arbitrary positioned content. Dimensions.


## Custom JavaScript

- RackCardStudio does not provide a general scripting engine or dedicated state API. A Panel action of type `javascript` may load an explicit local ES module under `/local/`; its default exported function receives `{panel, action, hass}`. This is user-authored code running in the dashboard browser, with the viewer's Home Assistant context. Only install code you trust, and never put secrets in a script. Timing, controller dependencies and other custom triggers are the user's responsibility.

- The rendered Panel is a `rackcardstudio-panel` element. Its registry identity is available in its configuration, and nested instances have a `data-panel-id` attribute. An action can be dispatched by its ID on that element, for example from a script attached to a different action:

```javascript
export default ({panel}) => {
  panel.dispatchEvent(new CustomEvent('rcs-action', {
    detail: {action_id: 'action02'}
  }));
};
```

- Omitting `action_id` dispatches the Panel's `default_action_id`. Do not dispatch the same JavaScript action recursively. Do not assume a global registry of DOM elements; nested cards have shadow roots. Use normal DOM mechanisms to find the intended rendered instance. Simple example. No script is run automatically on loading a rack by the native action mechanism. Custom script behavior and security remain the user's responsibility.


## Backup and export

- Use Settings → Tools → Actions. `rackcardstudio.backup` takes an optional `id`; omitting it backs up all registry definitions. Panel, Cluster, Unit and Rack backups include their dependency definitions, original IDs and entity associations. Save the returned `yaml` locally. Restore it using `rackcardstudio.restore_backup` with a fresh `request_id` and `yaml` or `items`. Restore preserves original IDs, including deleted definitions, and rejects conflicts atomically; a standalone child backup does not pull in its owning Unit. Parent ownership is derived. A full backup contains all placements. These are definition backups; separately back up local asset/script files, Home Assistant and its storage. Do not share full backups containing private information.

- `rackcardstudio.export_component` requires a Panel, Cluster or Unit `id` and returns portable YAML with dependency aliases. `rackcardstudio.import_component` imports that closed bundle and allocates new local IDs. Rack portable export is not supported. `export_unit` / `import_unit` are Unit-specific operations. Portable exports remove structured entity associations, private names and descriptions, VLANs and local identities; authored markup, CSS, scripts and media references are retained because they are part of the layout. **Review every file and all free text before sharing.** The response includes `review_required: true`; automatic removal of all private data from arbitrary authored content is impossible. Check scripts and embedded card configurations before importing.

```yaml
action: rackcardstudio.export_component
data:
  id: cid_custom_1
```

- Save reusable components with descriptive YAML filenames. An independently distributed package can include a `manifest.txt`, documenting type, contents, dependencies, versions, attribution, license and installation requirements. Equipment library. The integration does not download library packages or install external dependencies. ZIP packaging and local asset copies are manual.


### Backup and portable action specifications

- Permissions: Administrator for every action.
- Action: `rackcardstudio.backup`
  - Inputs:
    - `data.id`
      - Type: Canonical component ID string.
      - Required: No.
      - Default: All custom definitions.
      - Generic Ethernet ID: Empty backup list.
  - Response: Required.
    - `revision`: Integer.
    - `yaml`: String containing a list of mappings with `id` and `record`; original ID included within record.
  - Maximum YAML size: 1 MiB UTF-8.
  - Maximum serialized restore request size: 1 MiB; backup rejected if either limit would be exceeded.
- Action: `rackcardstudio.restore_backup`
  - Inputs: Common mutation parameters (`request_id`, exactly one of `items` or `yaml`, optional `expected_revision`).
  - Item:
    - `id`: Required canonical custom component ID string.
    - `record`: Required full definition mapping, including the matching assigned ID field.
    - Other item keys: Rejected.
  - Item count: Nonempty list; no 1000-record limit applies to restoration.
  - Size limit: Serialized request at most 1 MiB; raw YAML at most 1 MiB UTF-8.
  - Original IDs: May recover absent deleted identities; existing numeric identity conflicts rejected.
  - Allocation counters: Never decrease; ordinary allocation does not reuse committed IDs.
  - Validation: Duplicate or conflicting numeric IDs and invalid dependencies rejected atomically.
  - Response: Optional standard mutation result; restored original IDs.
- Actions: `rackcardstudio.export_component`, `rackcardstudio.export_unit`
  - Input `data.id`:
    - Type: Canonical component ID string.
    - Required: Yes.
    - Accepted root categories: Panels, Clusters, Units for `export_component`; Units only for `export_unit`.
  - Response: Required.
    - `revision`: Integer.
    - `yaml`: String containing a portable item list.
    - `review_required`: Boolean, always `true`.
  - Maximum YAML size: 1 MiB UTF-8.
- Actions: `rackcardstudio.import_component`, `rackcardstudio.import_unit`
  - Inputs: Common mutation parameters (`request_id`, exactly one of `items` or `yaml`, optional `expected_revision`).
  - Item:
    - `category`: Required string; `ethernet_ports`, `panels`, `clusters`, `units`.
    - `type`: Required string; supported code for category.
    - `alias`: Required unique string, full match `[a-z][a-z0-9_]{0,63}`.
    - `record`: Required definition mapping.
    - Other item keys: Rejected.
  - Item count: 1–1000.
  - Root: Exactly one Panel, Cluster or Unit for `import_component`; exactly one Unit for `import_unit`.
  - Dependencies: Closed bundle; references use quoted local `@alias` or allowed built-in generic Ethernet IDs. No private parent IDs, cycles or disconnected definitions.
  - Observable outcome: New local IDs; conflicting names receive a numeric suffix.
  - Response: Optional standard mutation result, with IDs and aliases.
  - Failure behavior: Atomic rejection; see common mutation parameters for revision and retry rules.

## Language preferences

- Available languages are English (`en`), Spanish (`es`), Mexican Spanish (`es-MX`), Spain Spanish (`es-ES`), German (`de`), French (`fr`), Dutch (`nl`), Italian (`it`), Polish (`pl`), Portuguese (`pt`), Russian (`ru`) and Simplified Chinese (`zh`). Home Assistant 2026.12 or later is the supported environment.

### Language selection

- For Rack, Unit, Cluster and Panel Cards, selection follows this order:

- 1. The current user's optional `input_select.rackcardstudio_language_<user_id>` helper.
- 2. The resolved language of the outermost containing card, inherited through nested cards.
- 3. The standalone card's optional dashboard YAML `language` value.
- 4. The logged-in user's Home Assistant interface language.
- 5. English (`en`).

- Omit `language` or use `language: auto` for automatic selection. An explicit language, for example `language: es-MX`, belongs to dashboard YAML, not to the equipment registry. Ethernet Port popups inherit their Cluster's language. User-authored equipment names, descriptions, custom table text and embedded HA cards are not translated by RackCardStudio.

- Language tags use BCP 47 syntax and are case-insensitive. An available regional catalog takes precedence over its base language; missing keys fall back to the base and then English. Unsupported or unavailable selections are skipped in the priority chain. Language changes update the interface without reloading the dashboard. Native Home Assistant action labels and service errors in Tools use Home Assistant's own language preference; RackCardStudio card messages use the card's resolved language. Home Assistant action translations also recognize `es-419` (base Spanish), `pt-BR` (the Brazilian Portuguese wording used in `pt`) and `zh-Hans` (Simplified Chinese). Home Assistant itself offers Spanish and Latin American Spanish rather than separate Mexican and Spain Spanish choices; use the RackCardStudio helper or card override for `es-MX` and `es-ES`. Traditional Chinese is not independently translated. The generic `zh` catalog uses Simplified Chinese.

### Optional personal language helper

- No helpers or Person entities are required. If a user wants a RackCardStudio language independent of their HA interface:

- 1. Obtain that user's internal HA user ID, not their display name or Person entity. In a logged-in HA browser session, the following read-only browser developer console expression returns the current user's ID: `document.querySelector('home-assistant').hass.user.id`. Do not share this ID publicly. Each participating user can obtain their own ID this way.
- 2. In Settings → Devices & services → Helpers, create a Dropdown helper. Set its entity ID to `input_select.rackcardstudio_language_<user_id>`, replacing `<user_id>` with the actual ID. Use lowercase characters in the entity ID.
- 3. Add `auto` and the desired available BCP 47 tags as dropdown options, for example `en`, `es`, `es-MX`. Select the desired value. `auto`, a missing helper or an unavailable/unsupported value allows the next preference to apply.

- HA helpers are ordinary shared HA entities, not an access-control mechanism. The unique user ID determines which helper RackCardStudio reads; HA permissions determine who may edit each helper. Nothing is stored in the equipment registry, and no helpers are created automatically.


## Equipment and component library

- RackCardStudio ships only standardized graphics and generic predefined layouts. Shared equipment definitions are separate from the integration and may be developed, distributed and documented independently. Users should obtain only the components they actually need. This page is the library index (https://github.com/LayAlejandro/ha-rack-card-studio/blob/main/docs/equipment-library.md); new community links can be added here without changing integration code. The downloadable community collection is not part of the integration.

- Portable Panel, Cluster and Unit definitions can be shared with descriptive YAML filenames and a `manifest.txt` in a normal ZIP archive. Keep model-specific logos, images, styles and scripts together with that equipment's definition in a flat directory. The manifest can list dependencies (integrations, custom cards, icon libraries), included assets, appearance variants, authorship, license and instructions. Documentation can be as detailed as the contributor provides. The integration does not automatically install packages or dependencies. See backup and portable export and contributing. Review all files for private information and untrusted code.

- Equipment asset installation:
  - Package: Portable YAML, equipment graphics, styles/scripts where required, manifest and instructions. No installation of package documentation.
  - Import YAML: Submit through registry import action; definitions are stored in registry, not a dashboard resource directory.
  - Recommended asset directory: `/config/www/rackcardstudio/equipment/<package-slug>/`.
  - Browser asset URL: `/local/rackcardstudio/equipment/<package-slug>/<filename>`.
  - Runtime assets must remain accessible; copying a YAML definition does not copy assets. This convention is not a validation requirement.
  - Shared package: Geometry, graphic rules and portable assets; no private entity references, VLAN assignments, port descriptions or rack placement. Local associations and settings are user-specific. Do not place user assets inside the integration installation directory.

### Library index

- Community equipment and reusable component links can be added here independently of the integration. Integration-owned examples document generic functionality, not specific manufacturer packages.


## Limitations and considerations

- RackCardStudio represents home and homelab equipment within Home Assistant. It provides a credible functional representation rather than exact manufacturer replicas. It uses Home Assistant entities and does not discover equipment or independently collect hardware telemetry. It is not a DCIM, asset inventory, IP address management or cable tracing system.

### Requirements and dimensions

- Home Assistant 2026.12 or later; administrator access for registry management.
- Rack capacity: 1–42U. Equipment: 1–4U; some Unit types have smaller limits. See dimensional standards and each component specification.
- Native port, indicator and mounting graphics are fixed-size. Dashboard scrolling may be necessary. Device display density and zoom vary. PST image replacements are limited to Panel image media and must match primary intrinsic dimensions.
- Custom CSS, fonts, remote media and embedded cards can affect the visible layout. Declared geometry is validated; verify the resulting display on the intended dashboard.
- Embedded custom cards, local assets and any data-producing integrations must be installed or supplied separately.
- Browser media support, remote-host permissions and autoplay restrictions apply.

### Privacy and user responsibilities

- Registry actions require administrator access. Configured static display metadata may be visible to authenticated dashboard users. Entity-driven bindings respect Home Assistant permissions; embedded cards use the viewing user's Home Assistant context.

- Keep credentials, tokens, private data and secrets out of equipment definitions, table markup, media URLs and scripts. A full definition backup includes local associations and is private. Portable exports remove structured private associations but cannot reliably sanitize arbitrary authored content. Review all shared files. Use trusted local scripts and verify any custom content before import.

- A Unit with invisible mounting ears requires appropriate physical support; RackCardStudio does not verify physical installation safety.


## Complete equipment composition example

- Action: `rackcardstudio.import`
- Purpose: Create nested Panels, an independent display selector, a custom Cluster, an Equipment Unit and a Rack in one atomic request.
- Result: Use the returned Rack ID in `custom:rackcardstudio-rack`; first selector activation changes to PoE, second restores the primary display.
- Identifiers: Replace the illustrative request token for a new operation.

```yaml
# Import through Settings > Tools > Actions. IDs are allocated by the registry.
action: rackcardstudio.import
data:
  request_id: example-custom-layout-01
  items:
    - category: panels
      type: custom
      alias: selector
      record:
        panel_name: Example selector
        background_color: '#333333'
        components:
          - kind: text
            width: 80
            height: 22
            text: Speed / PoE
        css: |
          .panel-component { font: bold 12px Arial; text-align: center; line-height: 22px; }
        actions:
          - id: action01
            trigger: tap
            primary: demoswitch
            secondary: display
            states: [poe, default]
        default_action_id: action01
    - category: panels
      type: custom
      alias: display
      record:
        panel_name: Example mode display
        background_color: '#222222'
        components:
          - kind: indicator
            icon: generic-status-rectangle-xs
            x: 3
            y: 7
            color: '#00CC66'
            alternate_state_demoswitch_display_poe_color: '#FF9900'
          - kind: text
            x: 18
            width: 62
            height: 22
            text: Speed
            alternate_state_demoswitch_display_poe_text: PoE
        panels:
          - panel_id: '@selector'
            y: 24
        css: |
          .component-text { font: 12px Arial; line-height: 22px; }
    - category: clusters
      type: custom
      alias: cluster
      record:
        cluster_name: Example custom cluster
        perimeter: false
        panels:
          - panel_id: '@display'
            x: 4
            y: 5
    - category: units
      type: equip
      alias: unit
      record:
        unit_name: Example custom unit
        perimeter: true
        alternate_state_demoswitch_display_poe_border_color: '#FF9900'
        clusters:
          - cluster_id: '@cluster'
    - category: racks
      type: bottom
      record:
        rack_name: Example custom rack
        units:
          - unit_id: '@unit'
            start_u: 1
```
