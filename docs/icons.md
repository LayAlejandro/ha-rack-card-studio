# Standard graphics

The 78 SVG source files under `media/` are authoritative. The integration embeds their exact markup in `frontend/rackcardstudio-icons.js` under `rackcardstudio:<filename-without-svg>`. The dimension catalog is derived from their intrinsic width and height. No external icon integration is required.

| Directory | Files |
|---|---:|
| `media/components/ethernet/` | 8 |
| `media/components/connectors/` | 11 |
| `media/indicators/rectangular/` | 6 |
| `media/indicators/circular/` | 12 |
| `media/rack/` | 20 |
| `media/units/` | 21 |

The dimensions of Ethernet and passive connector graphics are in [dimensional standards](dimensions.md). Status-free Ethernet artwork is also used for passive RJ45/SFP connectors. DB9 with mounting screws uses `connector-db9-with-screws-above` / `below`. The screws have transparent surrounding space. Passive colors remain `--connector-bg` (#FFFFFF) and `--connector-outline` (#666666). Ethernet zone identifiers and original defaults are retained; see [Ethernet graphics](ethernet-port-graphics.md). The above/below jack shape is mirrored vertically; text and the 10 × 8 trunk symbol remain upright, and status LEDs retain their horizontal positions. The pill measures 38 × 21 with 2 px radius. The number has a 17 px visible-height target; the stacked speed value and unit have 8 px visible-height targets separated by 1 px. The indicators each measure 10 × 8 px.

| Size | Rectangle | Circle | Circle with 1 px border | Circle with 2 px border |
|---|---|---|---|---|
| XXS | 8 × 5 | — | — | — |
| XS | 10 × 6 | — | — | — |
| Small | 11 × 9 | 9 × 9 | 11 × 11 | 13 × 13 |
| Standard | 12 × 10 | 10 × 10 | 12 × 12 | 14 × 14 |
| Large | 13 × 11 | 11 × 11 | 13 × 13 | 15 × 15 |
| XLarge | 14 × 12 | 12 × 12 | 14 × 14 | 16 × 16 |

Names follow `generic-status-rectangle-xxs`, `generic-status-rectangle-xs`, and the existing small/standard/large/xlarge conventions (see actual filenames); circular borders use `-border-1px` and `-border-2px`. Color variables: `--generic-status-color` and `--generic-status-border-color`. Graphics must not be stretched. When changing artwork, rebuild the full bundle and both dimension catalogs. [Original artwork license](../media/LICENSE.md).
