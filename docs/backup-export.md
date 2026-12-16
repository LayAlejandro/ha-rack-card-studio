# Backup and export

Use Tools → Actions. `rackcardstudio.backup` takes an optional `id`; omitting it backs up all registry definitions. Panel, Cluster, Unit and Rack backups include their dependency definitions, original IDs and entity associations. Save the returned `yaml` locally. Restore it using `rackcardstudio.restore_backup` with a fresh `request_id` and `yaml` or `items`. Restore preserves IDs and rejects conflicts atomically; a standalone child backup does not pull in its owning Unit. Parent ownership is derived. A full backup contains all placements. These are definition backups; separately back up local asset/script files, Home Assistant and its storage. Do not share full backups containing private information.

`rackcardstudio.export_component` requires a Panel, Cluster or Unit `id` and returns portable YAML with dependency aliases. `rackcardstudio.import_component` imports that closed bundle and allocates new local IDs. Rack portable export is not supported. `export_unit` / `import_unit` are Unit-specific operations. Portable exports remove structured entity associations, private names and descriptions, VLANs and local identities; authored markup, CSS, scripts and media references are retained because they are part of the layout. **Review every file and all free text before sharing.** The response includes `review_required: true`; automatic removal of all private data from arbitrary authored content is impossible. Check scripts and embedded card configurations before importing.

```yaml
action: rackcardstudio.export_component
data:
  id: cid_custom_1
```

Save reusable components with descriptive YAML filenames. An independently distributed package can include a `manifest.txt`, documenting type, contents, dependencies, versions, attribution, license and installation requirements. [Equipment library](equipment-library.md). The integration does not download library packages or install external dependencies. ZIP packaging and local asset copies are manual.
