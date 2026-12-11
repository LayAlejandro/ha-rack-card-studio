# Language preferences and translation contributions

RackCardStudio has independent UTF-8 JSON translation catalogs. Available catalogs are English (`en`), Spanish (`es`), Mexican Spanish (`es-MX`), Spain Spanish (`es-ES`), German (`de`), French (`fr`), Dutch (`nl`), Italian (`it`), Polish (`pl`), Portuguese (`pt`), Russian (`ru`) and Simplified Chinese (`zh`). Additional languages and regional variations do not require changes to the card renderers. Home Assistant 2026.12 or later is the supported environment.

## Language selection

For Rack, Unit, Cluster and Panel Cards, selection follows this order:

1. The current user's optional `input_select.rackcardstudio_language_<user_id>` helper.
2. The resolved language of the outermost containing card, inherited through nested cards.
3. The standalone card's optional dashboard YAML `language` value.
4. The logged-in user's Home Assistant interface language.
5. English (`en`).

Omit `language` or use `language: auto` for automatic selection. An explicit language, for example `language: es-MX`, belongs to dashboard YAML, not to the equipment registry. Ethernet Port popups inherit their Cluster's language. User-authored equipment names, descriptions, custom table text and embedded HA cards are not translated by RackCardStudio.

Language tags use BCP 47 syntax and are case-insensitive. Frontend catalog filenames use lowercase tags, e.g. `es-mx.json`; native HA catalogs use canonical BCP 47 casing, e.g. `es-MX.json`. An available regional catalog takes precedence over its base language; missing keys fall back to the base and then English. Unsupported or unavailable selections are skipped in the priority chain. Language changes update the interface without reloading the dashboard. Native Home Assistant action labels and service errors in Tools use Home Assistant's own language preference; RackCardStudio card messages use the card's resolved language. The native catalogs include exact-tag compatibility copies for `es-419` (base Spanish), `pt-BR` (the Brazilian Portuguese wording used in `pt`) and `zh-Hans` (Simplified Chinese). Home Assistant itself offers Spanish and Latin American Spanish rather than separate Mexican and Spain Spanish choices; use the RackCardStudio helper or card override for `es-MX` and `es-ES`. Traditional Chinese is not independently translated. The generic `zh` catalog uses Simplified Chinese.

## Optional personal language helper

No helpers or Person entities are required. If a user wants a RackCardStudio language independent of their HA interface:

1. Obtain that user's internal HA user ID, not their display name or Person entity. In a logged-in HA browser session, the following read-only browser developer console expression returns the current user's ID: `document.querySelector('home-assistant').hass.user.id`. Do not share this ID publicly. Each participating user can obtain their own ID this way.
2. In Settings → Devices & services → Helpers, create a Dropdown helper. Set its entity ID to `input_select.rackcardstudio_language_<user_id>`, replacing `<user_id>` with the actual ID. Use lowercase characters in the entity ID.
3. Add `auto` and the desired available BCP 47 tags as dropdown options, for example `en`, `es`, `es-MX`. Select the desired value. `auto`, a missing helper or an unavailable/unsupported value allows the next preference to apply.

HA helpers are ordinary shared HA entities, not an access-control mechanism. The unique user ID determines which helper RackCardStudio reads; HA permissions determine who may edit each helper. Nothing is stored in the equipment registry, and no helpers are created automatically.

## Complete source templates

| Catalog | Purpose |
| --- | --- |
| [`custom_components/rackcardstudio/frontend/translations/en.json`](../custom_components/rackcardstudio/frontend/translations/en.json) | Complete frontend labels, status vocabulary, configuration and card messages. |
| [`custom_components/rackcardstudio/translations/en.json`](../custom_components/rackcardstudio/translations/en.json) | Native HA action names, field descriptions, selector options and structured registry errors. |

To add a language, copy each English file to the corresponding locale filename (for example `fr.json`) in the same directory. Translate values only, preserving keys, JSON structure, placeholders such as `{id}` or `{p1}`, punctuation where significant and technical identifiers. Translate only differences for a regional frontend catalog if desired; omitted entries fall back automatically. Technical acronyms and entity IDs should not be changed. Internal diagnostics remain English. Native HA localization uses its own catalog naming and English fallback conventions. Keep native regional catalogs complete; native compatibility copies with mixed-case HA tags must be kept synchronized with their source. The resolver requests canonical BCP 47 tags for card-side native errors. Use canonical filenames for native catalogs and lowercase filenames for frontend catalogs.

Submit both locale files via a GitHub pull request or post them in a translation discussion with the language tag and regional variant. Do not include local user IDs, helper IDs, equipment definitions or server details. Review translations in context; right-to-left layout and text expansion should be checked visually. Incomplete frontend translations can be submitted with missing keys identified. English remains the canonical source template.

Validation checks JSON structure, placeholder parity, native action fields and locale resolution. Existing catalogs and tests should be updated when new user-facing text is added. No renderer changes should be necessary solely to introduce a language.
