# Limitations and considerations

RackCardStudio represents home and homelab equipment within Home Assistant. It provides a credible functional representation rather than exact manufacturer replicas. It uses Home Assistant entities and does not discover equipment, independently collect hardware telemetry, test the source sensor or verify the accuracy or freshness of supplied data. It is not a DCIM, asset inventory, IP address management or cable tracing system.

## Requirements and dimensions

- Home Assistant 2026.12 or later; administrator access for registry management.
- Rack capacity: 1–42U. Equipment: 1–4U; some Unit types have smaller limits. See [dimensional standards](technical/dimensions.md) and each component specification.
- Native port, indicator and mounting graphics are fixed-size. Dashboard scrolling may be necessary. Device display density and zoom vary. PST image replacements are limited to Panel image media and must match primary intrinsic dimensions.
- Custom CSS, fonts, remote media and embedded cards can affect the visible layout. Declared geometry is validated; verify the resulting display on the intended dashboard.
- Embedded custom cards, local assets and any data-producing integrations must be installed or supplied separately.
- Browser media support, remote-host permissions and autoplay restrictions apply.

## Privacy and user responsibilities

Registry actions require administrator access. Configured static display metadata may be visible to authenticated dashboard users. Entity-driven bindings respect Home Assistant permissions; embedded cards use the viewing user's Home Assistant context.

Keep credentials, tokens, private data and secrets out of equipment definitions, table markup, media URLs and scripts. A full definition backup includes local associations and is private. Portable exports remove structured private associations but cannot reliably sanitize arbitrary authored content. Review all shared files. Use trusted local scripts and verify any custom content before import.

A Unit with invisible mounting ears requires appropriate physical support; RackCardStudio does not verify physical installation safety.

See [backup and export](technical/backup-export.md), [custom CSS](technical/custom-css.md), and [custom JavaScript](technical/custom-javascript.md) for details.
