# Cluster Card examples

## Switch clusters with external information

The table above a two-row RJ45 cluster shows numbers, link indicators and arrows for the upper/lower ports. SFP and RJ45 retain their different status-free heights. Information areas can also appear below or between the port rows. Images use their configured height and preserve aspect ratio.

![External information area layouts](media/cluster-information-areas.png)

The indicator colors in this example are simulated. Import [external-information registry examples](cluster-information-areas.yaml) using Settings → Tools → Actions in YAML mode. For the image example, copy [the example strip](media/cluster-label-strip.svg) to `/config/www/cluster-label-strip.svg`. Use the returned component IDs in the dashboard with `type: custom:rackcardstudio-cluster` and `cluster_id: <returned ID>`.

## Conventional arrangements

The [cluster registry examples](cluster-registry.yaml) and [dashboard examples](cluster-cards.yaml) demonstrate active RJ45 and SFP layouts, staggered patch panels and mixed console connectors. See [Cluster Card reference](../docs/technical/cluster-card.md) for the row arrangements and appearance options.
