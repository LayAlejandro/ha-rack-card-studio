# Configuration

Cluster cards reference persistent registry IDs. Configure clusters in YAML for a fresh registry; the backend schema defines the exact supported fields, constraints and defaults. The registry is authoritative after initialization. Use the backend's explicit registry operations to update saved records; do not overwrite the live JSON.

```yaml
type: custom:ethernet-network-cluster
cluster_id: cid_demo_rj45
language: en
```

`used_for` selects switch, patch_panel or console. Cluster dimensions, orientation, numbering, staggering, labels, borders and padding are defined in the registry. Active port sensor bindings are explicit entity IDs or entity IDs with attributes (`entity_id:attribute`). The generic examples deliberately leave these unconfigured; assign actual entities from the installation rather than inventing hardware-specific names. Passive colors and extended information are stored in the associated device's passive port records. The Passive Port Configuration card uses a device `switch_id` and requires administrator access to save.

See `examples/ethernet_registry_example.yaml` for complete basic layouts and `custom_components/ethernet_registry/schema.json` for supported parameters. The patch-panel example is 2 rows by 6 physical columns with six occupied staggered positions. No hardware polling is required for these generic examples.
