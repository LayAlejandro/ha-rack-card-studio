# Technical reference

Applicable version: RackCardStudio 0.10.0. Requires Home Assistant 2026.12 or later.

This reference describes the supported configuration interfaces, values, validation and observable behavior. Start with the registry interfaces and dimensional standards, then consult the relevant component specification. The [user guide](user-guide.md) provides practical instructions; the [AI reference](ai-reference.md) represents the same functional specification in structured form.

## General specification

- [Installation and configuration](installation.md) — setup, instance limits, update mechanism, polling preference and resource management.
- [Live data and graphical updates](technical/live-data.md) — source independence, frontend updates, permissions and data flow.
- [Registry operations](technical/registry-operations.md) — actions, inputs, outputs, queries, edits and permissions.
- [Identifiers](technical/identifiers.md) — canonical component identities and type codes.
- [Validation](technical/validation.md) — common names, text and input rules.
- [Component relationships](technical/relationships.md) — references, ownership and placement.
- [Dimensional standards](technical/dimensions.md) — native artwork and geometry.
- [Language preferences](technical/translations.md) — language selection, inheritance and optional personal helpers.

## Components

- [Ethernet Port Definitions](technical/ethernet-port.md) — configuration, live bindings and fault rules.
- [Ethernet Port associations](technical/ethernet-port-associations.md) — all supported reading keys and interpretation.
- [Ethernet Port graphics](technical/ethernet-port-graphics.md) — color zones, modes, overrides and animation.
- [Cluster Cards](technical/cluster-card.md) — predefined and custom clusters, grids, connectors, configuration and information areas.
- [Panel Cards](technical/panel-card.md) — positioned content, nesting, tables, media and embedded cards.
- [Unit Cards](technical/unit-card.md) — equipment and other rack-mounted unit types.
- [Rack Cards](technical/rack-card.md) — capacity, placement, mounting and appearance.

## Graphics and interaction

- [Conditional graphical rules](technical/visual-rules.md) — numeric and exact conditions, precedence, animation and PST.
- [Standard graphics](technical/icons.md) — exact asset identifiers, dimensions and color variables.
- [Rack and Unit graphics](technical/rack-graphics.md) — mounting and mechanical graphics.
- [Panel actions](technical/panel-actions.md) — supported gestures and custom actions.
- [PST controls](technical/pst-controls.md) — alternate appearance properties and independent state sequences.
- [Custom CSS](technical/custom-css.md) — scoped layout and style configuration.
- [Custom JavaScript](technical/custom-javascript.md) — local action scripts and event dispatch.

## Backup and sharing

- [Backup and export](technical/backup-export.md) — local definition backups, restoration and portable bundles.
- [Equipment library](equipment-library.md) — component package organization and sharing.
- [Limitations and considerations](limitations.md) — display, dependencies, permissions and user responsibilities.
