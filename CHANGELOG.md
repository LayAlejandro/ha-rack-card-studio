# Changelog

## 0.9.2 (Rocío)

- Added an introduction to the installation confirmation dialog.
- Added invisible rack ears for Equipment Units and required a mounting option for rack placement.
- Corrected Equipment Unit side borders and ear alignment.
- Added an explicit release version parameter to the frontend resource URL.
- Documented component ID retrieval and mounting options.
- Added the project roadmap and AI assistance disclosure.
- Removed internal pre-release tracking instructions from the installation guide.

## 0.9.1 (Rocío)

- Corrected README logo presentation for GitHub and Marketplace and enabled voluntary Buy Me a Coffee funding.
- Documented Marketplace pre-release selection, local integration branding and entity association workflows.
- Reorganized the README introduction and scope, and replaced the rack preview with a 16U demonstration.
- Clarified Shelf Unit placement and corrected language, local media, bundled media, installation and icon documentation.

## 0.9.0

- Package the frontend, translation catalogs, branding and runtime media within the integration; use a single versioned entry point and stable YAML resource loader.
- Add single-entry setup, storage-managed resource registration and removal, and persistent registry lifecycle handling.
- Standardize release versions, correct native regional language filenames and retry transient connection/catalog failures.
- Render both-side, high-contrast 16 px U numbers within the mounting area without changing rack width.
- Add Marketplace metadata, validation workflows, privacy guidance and installation instructions for HA 2026.12 and later.

## Registry 0.8.0 / Localization 2.0.0

- Add German, French, Dutch, Italian, Polish, Portuguese, Russian, Simplified Chinese and regional Mexican/Spain Spanish catalogs; retain the original English and Spanish catalogs. Validate new catalog keys and placeholders.

- Independent BCP 47 frontend and HA-native catalogs; automatic per-user helper precedence, nested-card inheritance and regional/English fallback.
- Localize registry errors, native action labels and descriptions; preserve English diagnostics.
- Remove unused manufacturer-specific polling, obsolete translation terms and outdated references.
- Add GPLv3 software license, CC BY 4.0 artwork attribution and inactive funding configuration.
- Correct resource versions and extend localization regression tests.

## Ethernet Port 2.3

- Remove the obsolete registry WebSocket client and switch-ID subscription path; retain the current definition adapter, VLAN colors and optional palette.
- Use manufacturer-neutral switch examples with illustrative entity identifiers.

## Registry 0.7.0 / Unit and Rack Cards 0.2.0

- Add fixed 1U KVM and 1–4U storage drawer Units, with matching mandatory mounting ears and configurable graphic colors.
- Add four D-Ring cable management styles in 1U and 2U; enforce two-hole 1U and four-hole 2U ears.
- Preserve all 13 supplied SVGs and extend portable export, registry validation, previews and tests.
- Update SVG bundle to 0.4.0, Cluster to 1.8 and Panel to 0.2.1 for resource dependencies.

## Registry 0.6.0 / Unit Card 0.1.0 / Rack Card 0.1.0

- Add Equipment, Shelf, Blank and Cable Management Units; six Rack types with 1–42U capacity and fixed physical placement.
- Add mounting ear pairs, selectable screws and wall bolts, cabinet supports and unified rack colors using the original SVG artwork.
- Enforce child bounds, ownership, matching panel U size and nonoverlapping unit placement atomically.
- Add black default Cluster and Panel backgrounds; transparent backgrounds inherit Rack BG when installed.
- Add privacy-filtered portable Unit export/import with dependency aliases, independent local IDs and content placeholders.
- Document residential scope, community equipment sharing, configuration, dimensions, source-rendered graphic previews and automated tests.
- Update Cluster to 1.7, Panel to 0.2.0, configuration and shared registry client to 0.3.0, icon bundle to 0.3.0 and translations to 1.8.

## Registry 0.5.0 / Panel Card 0.1.0

- Add Table, Card and Media panel definitions, generated IDs, fixed total width and full-height 1U–4U dimensions.
- Validate component bounds, overlap, content type and the 5 px perimeter allocation.
- Add scoped HTML/CSS tables, live entity and attribute bindings, conditional colors and icons.
- Embed standard HA cards without rewriting their configuration; render images and video with configurable fit and playback.
- Extend the shared registry client and scoped views to panels; add YAML examples, documentation and tests.
- Update Cluster Card to 1.6 and Cluster Configuration to 0.2.1 for the shared registry-client resource version; update translations to 1.7.

## Registry 0.4.1 / Cluster Card 1.5 / Ethernet Port 2.2

- Set fixed 52 px active and passive connector graphics and fixed 9 px labels.
- Enforce a combined 5 px border and padding allocation per side and 0–4 px port separation.
- Display the first description line with width-based ellipsis.
- Define the 17-inch Unit width, 168 px rack-unit height and placement limits.

## Registry 0.4.0 / Cluster Card 1.4

- Add independent switch, patch panel and console cluster definitions, with coordinate-based assignments and passive connector settings.
- Add filtered Ethernet Port selection, cross-cluster reuse and generic ports.
- Add per-cluster and per-port configuration, long-press access, conditional controls and save/discard navigation.
- Require confirmation for destructive layout and type changes; delete removed and incompatible port data.
- Add scoped dashboard views, registry revision subscriptions and English/Spanish configuration labels.
- Add cluster configuration reference and four dashboard layouts.

## Registry 0.3.0 / Ethernet Port renderer 2.1

- Define RJ45 and SFP Ethernet Port records with shared validation and generated IDs.
- Add 100 optional sensor associations, entity-backed zone overrides and predefined mode defaults.
- Add a renderer adapter for definition catalogs, placement and configured information rows.
- Add registry action examples and Ethernet Port reference documentation.

## Registry 0.2.0

- Add atomic create, import, update, replace and delete operations; filtered query and YAML export.
- Add dependency validation, ID reference updates, request deduplication and HA actions.

## Registry 0.1

- Add common schema, identifiers, validation, storage and transaction management.

## Repository snapshot v0.2

- Include all 17 original SVGs, with one symmetrical USB-C asset.
- Expand icon bundle to v0.2.0.
- Cluster Card v1.3 imports the bundle and uses namespaced full SVG markup for passive connectors and the shared preview.
- Preserve independent outline and background colors and existing active port rendering.

## Initial repository snapshot

- Preserve active port graphics v2.0, popup v1.5, cluster v1.2, passive configuration v0.2, translations v1.3 and registry backend v1.2.0.
- Include VLAN setup v2.1 as a related configuration dependency.
- Extract four active SVG sources verbatim and create base namespace-aware SVG bundle v0.1.0.
- Add clean example registry and standalone dashboard configurations.
