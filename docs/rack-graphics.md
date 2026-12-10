# Rack and Unit graphics

Original SVG assets are stored under `icons/` and exposed by the project-local SVG bundle. These previews were rendered from the actual assets and renderers in Chromium. Documentation images are scaled for readability; runtime dimensions remain fixed.

![Mounting ears and posts](../examples/media/rack-mounting-graphics.png)

![Fasteners and cabinet supports](../examples/media/rack-hardware-graphics.png)

| Graphic | Native dimensions | Color variables |
|---|---|---|
| `rack-post-{left,right}-1u` | 96 × 168 | `--rack-metal-color`, `--rack-hole-color` |
| `rack-ear-{left,right}-*` | 84 × 168U | Same variables, independently scoped |
| `rack-screw-{hex,phillips,flat}` | 36 × 36 | `--bolt-head-color` |
| `lag-bolt-hex`, `lag-bolt-washer`, `lag-screw-phillips` | 48 × 48 | `--bolt-head-color` |
| `caster-wheel` | 192 × 96 | `--bolt-head-color`, `--caster-wheel-color` |
| `leveling-foot` | 192 × 96 | `--bolt-head-color`, `--leveling-pad-color` |
| `brush-panel-{1,2}u` | 1632 × 168U | `--brush-border-color` |
| `slot-manager-{simple,dense}-{1,2}u` | 1632 × 168U | `--cable-manager-bg`, `--cable-manager-highlight`, `--cable-manager-notch` |
| `vented-panel-tile-{normal,small}-1u` | 96 × 168 | `--vent-panel-bg`, `--vent-panel-hole` |

| `kvm-panel` | 1632 × 168 | `--kvm-bg-color`, `--kvm-handle-color`, `--kvm-eject-color` |
| `storage-drawer-{1,2,3,4}u` | 1632 × 168U | `--drawer-bg-color`, `--drawer-lock-color` |
| `d-ring-velcro*` | 1632 × 168U | `--d-ring-bg-color`, `--d-ring-strap-color`, `--d-ring-hole-color` (perforated versions) |

![KVM and storage drawers](../examples/media/kvm-drawer-graphics.png)

Runtime values come from the Unit and Rack registry fields rather than the raw SVG fallbacks. The mounting ear pair aligns against the equipment body and overlays the post; holes are centered at 24, 84 (three-hole 1U only), and 144 px from each U top. The post SVGs are repeated only within usable U slots. All mounting screws are rendered by the Rack, according to the Unit's enabled pairs. Wall mounting uses the larger lag bolts.

![Cable management](../examples/media/cable-management-graphics.png)

![Vented and solid panels, shelf](../examples/media/blank-panel-graphics.png)

![Rack styles](../examples/media/rack-types.png)

See [Unit Cards](unit-card.md) and [Rack Cards](rack-card.md) for actual defaults, color inheritance and available options. Regenerate preview sheets with `python tests/render_graphics.py` using Playwright and Chromium.
