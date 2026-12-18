# Backup and export

Use Settings → Tools → Actions. `rackcardstudio.backup` takes an optional `id`; omitting it backs up all registry definitions. Panel, Cluster, Unit and Rack backups include their dependency definitions, original IDs and entity associations. Save the returned `yaml` locally. Restore it using `rackcardstudio.restore_backup` with a fresh `request_id` and `yaml` or `items`. Restore preserves original IDs, including deleted definitions, and rejects conflicts atomically; a standalone child backup does not pull in its owning Unit. Parent ownership is derived. A full backup contains all placements. These are definition backups; separately back up local asset/script files, Home Assistant and its storage. Do not share full backups containing private information.

`rackcardstudio.export_component` requires a Panel, Cluster or Unit `id` and returns portable YAML with dependency aliases. `rackcardstudio.import_component` imports that closed bundle and allocates new local IDs. Rack portable export is not supported. `export_unit` / `import_unit` are Unit-specific operations. Portable exports remove structured entity associations, private names and descriptions, VLANs and local identities; authored markup, CSS, scripts and media references are retained because they are part of the layout. **Review every file and all free text before sharing.** The response includes `review_required: true`; automatic removal of all private data from arbitrary authored content is impossible. Check scripts and embedded card configurations before importing.

```yaml
action: rackcardstudio.export_component
data:
  id: cid_custom_1
```

Save reusable components with descriptive YAML filenames. An independently distributed package can include a `manifest.txt`, documenting type, contents, dependencies, versions, attribution, license and installation requirements. [Equipment library](../equipment-library.md). The integration does not download library packages or install external dependencies. ZIP packaging and local asset copies are manual.

## Action interface

All actions require administrator access. The four import/restore mutation parameters follow the common registry mutation specification: `request_id`, exactly one of `items` or `yaml`, and optional `expected_revision`.

| Action | Additional input requirements | Response |
|---|---|---|
| `rackcardstudio.backup` | Optional `id`, canonical custom component ID; omit for all definitions. A generic Ethernet ID returns an empty list. | `revision` (integer), `yaml` (string containing list of `{id, record}` mappings) |
| `rackcardstudio.restore_backup` | Each item must contain exactly `id` (custom canonical ID) and `record` (full record including the matching assigned ID field). | Optional standard mutation result; original IDs are restored. |
| `rackcardstudio.export_component` | Required `id` (canonical Panel, Cluster or Unit ID). | `revision` (integer), `yaml` (string containing portable item list), `review_required` (boolean, always true). |
| `rackcardstudio.export_unit` | Required `id` (canonical Unit ID). | Same as `export_component`. |
| `rackcardstudio.import_component` | Each portable item contains exactly `category`, `type`, `alias` and `record`. One root Panel, Cluster or Unit; closed dependencies. | Optional standard mutation result; new IDs and aliases. |
| `rackcardstudio.import_unit` | Same as `import_component`, except the root must be a Unit. | Optional standard mutation result; new IDs and aliases. |

Backup and portable export YAML is limited to 1 MiB (UTF-8). A backup must also fit the 1 MiB serialized restore request limit. Restore accepts any nonempty number of records within these size limits, including more than 1000, and rejects duplicate IDs, conflicting numeric identities, duplicate names or invalid dependencies atomically. Restoration does not lower allocation counters; it never overwrites an existing definition. Ordinary creation and import continue to use newly allocated identities. An empty backup is valid output but cannot be submitted as a restore mutation. A portable import requires 1–1000 records, unique aliases conforming to `[a-z][a-z0-9_]{0,63}`, one root and no cycles or disconnected definitions. References in a portable bundle use quoted local `@alias` values or permitted built-in generic Ethernet IDs; private parent IDs are not accepted. Names that conflict on import are made unique by adding a numeric suffix. See [registry operations](registry-operations.md) for revision, atomicity and retry behavior.
