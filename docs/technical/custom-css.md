# Custom CSS

Cluster and Panel definitions accept `css` (inline string) and `css_file` (local `/local/...css` URL). When both are supplied, file styles precede inline styles. CSS is applied within each card's shadow root; child cards have separate roots. No graphical custom-layout builder is provided. Build with registry actions and optionally use the existing predefined layouts.

Declare the occupied component rectangles (`x`, `y`, `width`, `height`) and nested Panel positions first. CSS may arrange them within the derived extent, for example using class selectors, Grid, Flexbox or absolute positioning. The default positions are inline styles; use a targeted `!important` rule to override a position when needed. Custom styles can target `.panel-content`, `.panel-component`, `.nested-panel` and the Cluster's `.cluster`, `.outer`, `.port-stack`, `.label`, `.information-area` and `.panel-layer`. Do not target or resize native graphics, transform a card to a different scale, modify its fixed height, escape the boundary, or hide overflow to disguise an invalid layout. `@import`, shadow-boundary selectors, and obvious inline scaling declarations are rejected. External CSS is loaded when displayed and cannot be fully checked on acceptance. Do not include secrets in styles or use untrusted scripts.

```yaml
css: |
  .panel-content { color: #FFFFFF; }
  .panel-component { text-align: center; }
```

[Custom layout example](../../examples/custom-layout.yaml). Registry checks known structure and bounds before committing. CSS layout engines, fonts, external image dimensions and embedded cards can vary; test your own result. There is no continuous validation after acceptance. Custom CSS cannot change native port or indicator dimensions. The user is responsible for the occupied dimensions of arbitrary positioned content. [Dimensions](dimensions.md).
