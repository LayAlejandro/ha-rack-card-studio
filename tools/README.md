# Developer tools, help and support

The tools and examples in this directory help equipment authors discover available information, make it available in Home Assistant, and understand how to obtain reliable readings without overwhelming equipment. They are independent resources, not installed components or runtime dependencies of RackCardStudio. SNMP is one possible source of equipment information; use any suitable Home Assistant integration or static configuration.

## Available utilities

| Utility | Purpose |
| --- | --- |
| [SNMP Equipment Walkthrough](snmp-walkthrough/README.md) | Profile-based, read-only SNMP discovery, local MIB analysis and resumable JSON results |
| [SNMP JSON-to-text converter](snmp-json-to-text/README.md) | Offline conversion of discovery JSON into readable sections |
| [Equipment examples](examples/README.md) | Reference scripts illustrating discovery, data interpretation and controlled polling |

For AI-assisted use, see the [walkthrough AI reference](snmp-walkthrough/ai-reference.md) and [converter AI reference](snmp-json-to-text/ai-reference.md). These describe usage, not integration development instructions.

## 1. Discover available information

Start with the manufacturer's model-specific documentation and MIB files, including imports and revision differences. Identify the equipment's SNMP version, access settings and IP. Use an authorized read-only account and consult the [walkthrough operating instructions](snmp-walkthrough/README.md). For Home Assistant, the reference environment is [Terminal & SSH](https://github.com/home-assistant/app-ssh/blob/main/ssh/DOCS.md) v10.6.0; follow the application's own installation instructions and the utility's dependency guide. It runs outside Home Assistant Core.

Select a profile appropriate to the equipment (switch, UPS, NAS, server, etc.) and inspect relevant standard and manufacturer-specific objects. A MIB describes object types, access, enumerations, indexes, units and notification definitions. The actual agent may omit objects or expose only a limited view. Distinguish a retrieved value, a documented object with no observed value, a failed query and an unsolicited notification. Retain numeric OIDs and raw responses; do not infer hardware capabilities from missing values. Use the converter to review the saved JSON.

### Equipment freezes and recovery

Some agents become unresponsive under discovery load without rebooting. The device may continue forwarding traffic while its management agent stops responding, or equipment operation itself may be affected. A manual reset may be necessary, but avoid repeated resets just to complete a walk. Check logs, management connectivity, CPU and vendor guidance. Use conservative pacing and small sections during a suitable maintenance window on fragile equipment. Pause other pollers if needed, and resume from a saved checkpoint after access is restored. A communication timeout is not proof of device power-off. The walkthrough never reboots equipment.

The [TP-Link recovery example](examples/tp-link-t1600g-52ps-v4/README.md) shows a targeted shell-based investigation which preserves earlier results and skips completed objects. Its actual manufacturer OIDs are useful for that equipment family, but firmware, hardware revisions and permissions can change the available data.

## 2. Make equipment information available in Home Assistant

After discovering the relevant OIDs, choose a suitable HA integration or an independent source implementation. Determine which information is a scalar, table column, instance, enumeration, counter or derived value. Identify row indexes rather than assuming they equal physical port numbers. Verify units, scale and counter width against the MIB and observed readings. For example, sysUpTime is hundredths of a second; a speed may be in bits per second or megabits per second depending on its object. Use a verified conversion and expose the corresponding HA unit when applicable.

Choose stable entity IDs and attributes, and define which fields are meaningful for the equipment. Aggregate structured information such as VLANs or LAGs with the appropriate indexes. Treat missing values as unknown, not zero or a healthy state. When a vendor supplies only a fan state-change notification, use a suitable trap receiver if needed; do not try to poll the notification OID as a sensor. A numeric live uptime is evidence of a responding agent; a cached reading is not proof of current power. Derived values need explicit inputs and rules, and should not imply more precision or freshness than the source provides.

The [topology reference example](examples/tp-link-t1600g-52ps-v4/README.md) illustrates PySNMP retrieval of VLANs, LAGs and port indexes and replacement of a complete validated cache. It runs in a different environment from Terminal & SSH and is not an installable generic integration. Consult the [Home Assistant developer documentation](https://developers.home-assistant.io/docs/core/entity/sensor/) for actual sensor and integration implementation requirements.

## 3. Polling and maintaining equipment telemetry

A discovery utility is not a continuous polling engine. For an operational integration, classify information according to how quickly it changes and how it is used. Identity and configuration seldom require frequent reads; connection state or active measurements may need more frequent updates. Stagger requests, prevent overlapping jobs, limit retries and avoid replaying large backlogs after a failure. Read inexpensive prerequisites before querying dependent values where applicable (for example, link state before traffic counters, PoE eligibility before power readings). Select request batching only when supported and tested on the actual equipment.

Use equipment-appropriate pacing, CPU thresholds when a verified CPU OID is available, and bounded timeouts. Retain timestamps, distinguish old cached observations from current readings, and avoid treating communication errors as normal measurements. Store valid data progressively and atomically; decide how to handle incomplete tables, missing values and counter discontinuities. Pause when management access is unresponsive, investigate, and recover without assuming that repeated requests or automatic reboots are safe. Coordinate discovery and ongoing polling, since each adds load.

The [JetStream backend reference example](examples/tp-link-t1600g-52ps-v4/README.md) demonstrates a profile-driven scheduler, single polling worker, CPU protection, request dependencies, caching and HA entity publication. Its 50% CPU threshold, viewer gating and polling intervals are equipment-specific examples, not universal defaults. It relies on a separate validated profile and Home Assistant environment. It is not a generic production-ready integration or a dependency of the utilities.

## 4. Use the information in RackCardStudio

Once HA entities are available, associate their states and attributes with equipment graphics and rules. RackCardStudio consumes the supplied HA information, including subsequent frontend state updates; it does not poll devices or validate telemetry accuracy. See [Equipment library](../docs/equipment-library.md) and [Live data](../docs/technical/live-data.md). A user can develop equipment locally without publishing the definition or source data.

## 5. Local processing, privacy and sharing

The utilities do not upload any information anywhere, including GitHub. Live SNMP discovery only contacts the chosen IP; cataloging and conversion run locally. Sharing results, examples or equipment definitions with the RackCardStudio GitHub repository is completely optional. No GitHub account or connection is needed to use the tools. Raw observations may contain IP/MAC addresses, serial numbers, usernames, contact names, routing and other private configuration; review and sanitize reports and filenames before publication. Never publish credentials or unredacted private configuration. Keep the tools and their dependencies separate from `custom_components/`. For contributions, see [CONTRIBUTING.md](../CONTRIBUTING.md). All published utilities and examples are covered by the repository's [GPLv3 license](../LICENSE).
