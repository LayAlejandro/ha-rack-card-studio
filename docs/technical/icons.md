# Standard graphics

The 78 bundled SVG graphics are available within RackCardStudio using `rackcardstudio:<filename-without-svg>`. Use the native dimensions for card layout. No external icon integration is required. This namespace is not a general Home Assistant icon provider.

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

Names follow `generic-status-rectangle-xxs`, `generic-status-rectangle-xs`, and the existing small/standard/large/xlarge conventions (see actual filenames); circular borders use `-border-1px` and `-border-2px`. Color variables: `--generic-status-color` and `--generic-status-border-color`. Graphics must not be stretched. [Original artwork license](../../media/LICENSE.md).

## Bundled graphic catalog

The names below are the exact identifiers without the `rackcardstudio:` prefix. CSS variables apply to the corresponding artwork; defaults are the values embedded in the SVG.

| Identifier | Width × height (px) | CSS variables and defaults |
|---|---|---|
| `brush-panel-1u` | 1632 × 168 | `--brush-border-color`: `#000000` |
| `brush-panel-2u` | 1632 × 336 | `--brush-border-color`: `#000000` |
| `caster-wheel` | 192 × 96 | `--bolt-head-color`: `#AEB8C2`; `--caster-wheel-color`: `#262A2E` |
| `connector-db9-above` | 62 × 30 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-db9-below` | 62 × 30 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-db9-with-screws-above` | 116 × 30 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-db9-with-screws-below` | 116 × 30 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-a-above` | 48 × 20 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-a-below` | 48 × 20 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-c` | 32 × 11 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-micro-b-above` | 27 × 8 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-micro-b-below` | 27 × 8 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-mini-b-above` | 27 × 13 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `connector-usb-mini-b-below` | 27 × 13 | `--connector-bg`: `#FFFFFF`; `--connector-outline`: `#666666` |
| `d-ring-velcro-1u` | 1632 × 168 | `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-2u` | 1632 × 336 | `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-5ring-1u` | 1632 × 168 | `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-5ring-2u` | 1632 × 336 | `--d-ring-bg-color`: `#000000`; `--d-ring-hole-color`: `#E7E8E3`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-5ring-solid-1u` | 1632 × 168 | `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-5ring-solid-2u` | 1632 × 336 | `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-solid-1u` | 1632 × 168 | `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E` |
| `d-ring-velcro-solid-2u` | 1632 × 336 | `--d-ring-bg-color`: `#000000`; `--d-ring-strap-color`: `#262A2E` |
| `ethernet-port-above-no-status` | 52 × 42 | `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default` |
| `ethernet-port-above` | 52 × 52 | `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default` |
| `ethernet-port-below-no-status` | 52 × 42 | `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default` |
| `ethernet-port-below` | 52 × 52 | `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default` |
| `ethernet-sfp-above-no-status` | 62 × 44 | `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default` |
| `ethernet-sfp-above` | 62 × 54 | `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default` |
| `ethernet-sfp-below-no-status` | 62 × 44 | `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default` |
| `ethernet-sfp-below` | 62 × 54 | `--ethernet-alternate-status`: `#999999`; `--ethernet-jack-bg`: `#FFFFFF`; `--ethernet-jack-outline`: `#666666`; `--ethernet-link-status`: `#999999`; `--ethernet-outer-outline`: `currentColor`; `--ethernet-pill-bg`: `var(--ethernet-pill-bg-default`; `--ethernet-pill-text`: `var(--ethernet-pill-text-default`; `--ethernet-port-bg`: `var(--ethernet-port-bg-default`; `--ethernet-trunk-status`: `var(--ethernet-port-bg, var(--ethernet-port-bg-default` |
| `generic-status-circle-large-border-1px` | 13 × 13 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-large-border-2px` | 15 × 15 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-large` | 11 × 11 | `--generic-status-color`: `#999999` |
| `generic-status-circle-small-border-1px` | 11 × 11 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-small-border-2px` | 13 × 13 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-small` | 9 × 9 | `--generic-status-color`: `#999999` |
| `generic-status-circle-standard-border-1px` | 12 × 12 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-standard-border-2px` | 14 × 14 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-standard` | 10 × 10 | `--generic-status-color`: `#999999` |
| `generic-status-circle-xlarge-border-1px` | 14 × 14 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-xlarge-border-2px` | 16 × 16 | `--generic-status-border-color`: `#666666`; `--generic-status-color`: `#999999` |
| `generic-status-circle-xlarge` | 12 × 12 | `--generic-status-color`: `#999999` |
| `generic-status-rectangle-large` | 13 × 11 | `--generic-status-color`: `#999999` |
| `generic-status-rectangle-small` | 11 × 9 | `--generic-status-color`: `#999999` |
| `generic-status-rectangle-standard` | 12 × 10 | `--generic-status-color`: `#999999` |
| `generic-status-rectangle-xlarge` | 14 × 12 | `--generic-status-color`: `#999999` |
| `generic-status-rectangle-xs` | 10 × 6 | `--generic-status-color`: `#999999` |
| `generic-status-rectangle-xxs` | 8 × 5 | `--generic-status-color`: `#999999` |
| `kvm-panel` | 1632 × 168 | `--kvm-bg-color`: `#000000`; `--kvm-eject-color`: `#5B5D61`; `--kvm-handle-color`: `#963B40` |
| `lag-bolt-hex` | 48 × 48 | `--bolt-head-color`: `#AEB8C2` |
| `lag-bolt-washer` | 48 × 48 | `--bolt-head-color`: `#AEB8C2` |
| `lag-screw-phillips` | 48 × 48 | `--bolt-head-color`: `#AEB8C2` |
| `leveling-foot` | 192 × 96 | `--bolt-head-color`: `#AEB8C2`; `--leveling-pad-color`: `#262A2E` |
| `rack-ear-left-1u-2hole` | 84 × 168 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-left-1u-3hole` | 84 × 168 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-left-2u-4hole` | 84 × 336 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-left-3u-6hole` | 84 × 504 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-left-4u-8hole` | 84 × 672 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-right-1u-2hole` | 84 × 168 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-right-1u-3hole` | 84 × 168 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-right-2u-4hole` | 84 × 336 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-right-3u-6hole` | 84 × 504 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-ear-right-4u-8hole` | 84 × 672 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-post-left-1u` | 96 × 168 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-post-right-1u` | 96 × 168 | `--rack-hole-color`: `#E7E8E3`; `--rack-metal-color`: `#262A2E` |
| `rack-screw-flat` | 36 × 36 | `--bolt-head-color`: `#AEB8C2` |
| `rack-screw-hex` | 36 × 36 | `--bolt-head-color`: `#AEB8C2` |
| `rack-screw-phillips` | 36 × 36 | `--bolt-head-color`: `#AEB8C2` |
| `slot-manager-dense-1u` | 1632 × 168 | `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB` |
| `slot-manager-dense-2u` | 1632 × 336 | `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB` |
| `slot-manager-simple-1u` | 1632 × 168 | `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB` |
| `slot-manager-simple-2u` | 1632 × 336 | `--cable-manager-bg`: `#000000`; `--cable-manager-highlight`: `#93999F`; `--cable-manager-notch`: `#C7C9CB` |
| `storage-drawer-1u` | 1632 × 168 | `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2` |
| `storage-drawer-2u` | 1632 × 336 | `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2` |
| `storage-drawer-3u` | 1632 × 504 | `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2` |
| `storage-drawer-4u` | 1632 × 672 | `--drawer-bg-color`: `#000000`; `--drawer-lock-color`: `#AEB8C2` |
| `vented-panel-tile-normal-1u` | 96 × 168 | `--vent-panel-bg`: `#000000`; `--vent-panel-hole`: `#E7E8E3` |
| `vented-panel-tile-small-1u` | 96 × 168 | `--vent-panel-bg`: `#000000`; `--vent-panel-hole`: `#E7E8E3` |
