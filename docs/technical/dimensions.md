# Dimensional standards

All dimensions are integer CSS pixels at the 96 ppi reference. The dashboard may scroll; native graphic dimensions must never be scaled to make a layout fit. Display zoom and physical monitor density may differ.

## Hierarchy and available area

Rack → Unit → Cluster → Panel (including nested Panels). Equipment is 1632 px wide and 168 px per U, 1–4U. Rack mounting dimensions remain as specified in [rack graphics](rack-graphics.md).

An Equipment Unit and a Cluster each have an independent `perimeter` boolean (default true). When enabled the combined border and inside/outside padding is 5 px per side (default 1 + 2 + 2); when disabled all three consume zero space. `show_border: false` merely hides the border while retaining its allocation. Panels have no built-in perimeter.

| U | Unit height | Cluster interior with both perimeters | With one perimeter | With neither |
|---:|---:|---:|---:|---:|
| 1 | 168 | 148 | 158 | 168 |
| 2 | 336 | 316 | 326 | 336 |
| 3 | 504 | 484 | 494 | 504 |
| 4 | 672 | 652 | 662 | 672 |

The Unit interior width is 1622 px with perimeter, 1632 without. Mounted Clusters occupy the full Unit interior height, and have `vertical_offset: 0`. They must match the parent `unit_size`. A standalone Cluster uses `168U - 10` as its target height. Shelf Units use 1632 × (168U − shelf thickness). Clusters cannot stack vertically or overlap. Each Cluster is at most 1632 px wide, and the Unit validates the combined occupied rectangles against its available interior.

## Native artwork

| Graphic | Width × height |
|---|---|
| RJ45 integrated | 52 × 52 |
| RJ45 status-free | 52 × 42 |
| SFP integrated | 62 × 54 |
| SFP status-free | 62 × 44 |
| USB-A | 48 × 20 |
| USB Mini-B | 27 × 13 |
| USB Micro-B | 27 × 8 |
| USB-C | 32 × 11 |
| DB9 | 62 × 30 |
| DB9 with screws | 116 × 30 |

The RJ45 and SFP above/below variants have the same footprint. See [icons](icons.md) for indicators and other artwork.

## Predefined Cluster layout

Column width is the maximum native connector width in that column. Row height is the maximum native connector height in that row, plus 10 px for each visible number/description label that is not moved to an information table. Horizontal and vertical spacing are independently configured with `horizontal_padding_between_ports` and `vertical_padding_between_ports` (each 0–4 px, default 2). External information table rows have a 10 px height for number, description and direction, or the selected indicator's native height. An image uses its declared height. Multiple information areas may occupy the same position; gaps between vertical tracks use vertical spacing.

Content width equals the sum of column widths and horizontal gaps. Content height equals the sum of row heights, information heights and vertical gaps. Add 10 px in each dimension if Cluster perimeter is enabled. Cluster width is the derived occupied width; its allocated height is the full target height, never the content height. Unused vertical space is permitted. Content exceeding the usable height is rejected. Custom Clusters derive width from the positioned Panels instead; mixed layouts include both the predefined grid and Panel bounds. Dashboard-only Console number-row reservations must fit in the available height and must not overlap a nested Panel without custom CSS; invalid reservations show an error rather than cropping content.

## Panels and custom CSS

Panel width and height are derived from the largest right and bottom extents of the declared component rectangles and child Panels. All coordinates are nonnegative integer pixels relative to the interior origin. Graphic and indicator components derive dimensions from the bundled SVG; text, table, media and embedded HA card components declare their allocation. Panels have no U setting or mandatory border. Nested panels have their own local origin. The registry calculates the declared extent before accepting a definition. Direct components and nested Panel rectangles may touch but must not overlap unless the containing Cluster or Panel declares custom CSS. CSS can change arrangement within these allocations, but must not resize standardized graphics or cause overflow. Explicitly establish occupied rectangles for absolutely positioned elements. See [custom CSS](custom-css.md) and [validation](validation.md).

Known invalid geometry is rejected atomically. Arbitrary CSS, external images, browser font/layout differences and third-party cards cannot be fully validated in the registry. Verify the result on your own dashboard; there is no continuous geometry validator during normal rendering.
