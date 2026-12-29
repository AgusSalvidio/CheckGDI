# Configuration

[← Back to README](../README.md)

CheckGDI reads its settings from a `.env` file in the project root. Copy
[`.env.example`](../.env.example) to `.env` and edit it; the example file
documents each value inline.

Most of the visual settings can also be changed from the app itself (see
[Customization](customization.md)). The `.env` values are the starting point;
once you save a design from the app, it is kept in a profile and takes
precedence.

## Monitoring

| Variable                 | Default | Description                                                                 |
| ------------------------ | ------- | --------------------------------------------------------------------------- |
| `PROCESS_NAMES`          | `abt`   | Process names to monitor, comma-separated (partial match, case-insensitive) |
| `POLL_INTERVAL`          | `10`    | Seconds between refreshes                                                   |
| `GDI_WARN_THRESHOLD`     | `100`   | Count at which the indicator turns yellow                                   |
| `GDI_CRITICAL_THRESHOLD` | `300`   | Count at which the indicator turns red, and notifications are sent          |
| `GDI_MAX`                | `10000` | GDI limit per process on Windows; sets the scale of bars and gauges         |

To monitor several processes, separate them with commas:

```dotenv
PROCESS_NAMES=abt,hyperspace,bell
```

## Notifications

| Variable                | Default | Description                                                               |
| ----------------------- | ------- | ------------------------------------------------------------------------- |
| `NOTIFICATION_ENABLED`  | `true`  | Show a desktop notification when a process reaches the critical threshold |
| `NOTIFICATION_COOLDOWN` | `60`    | Minimum seconds between notifications for the same process (PID)          |

Notifications always use `GDI_CRITICAL_THRESHOLD` from `.env`. The yellow and
red zones you set in the app only change how the gauge looks.

## Display

| Variable          | Default | Description                                                               |
| ----------------- | ------- | ------------------------------------------------------------------------- |
| `SHOW_BAR`        | `true`  | Show the progress bar under each process card                             |
| `SHOW_PERCENTAGE` | `true`  | Show the percentage inside the bar (requires `SHOW_BAR=true`)             |
| `VIEW_STYLE`      | `bars`  | `bars` (progress bar) or `gauge` (RPM-style dial, GDI count in thousands) |

## Gauge design

These apply when `VIEW_STYLE=gauge`. See
[Customization](customization.md#gauge-styles) for what each style and needle
looks like.

| Variable                    | Default      | Description                                                                                                                   |
| --------------------------- | ------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| `GAUGE_STYLE`               | `classic`    | `classic`, `retro`, `veglia`, `ferrari`, `aston`, `american`, `amber`, `german`, `jdm`, `telemetry`, `digital` or `grandprix` |
| `NEEDLE_STYLE`              | `auto`       | Needle shape for the analog designs: `auto` (each design's own), `classic`, `sport`, `twin`, `line`, `slim` or `tipped`       |
| `NEEDLE_COLOR`              | `auto`       | `auto` (style default) or a hex color like `#ff6600`                                                                          |
| `NEEDLE_THICKNESS`          | `1.0`        | Needle thickness multiplier for the analog designs, from `0.5` (thin) to `3.0` (thick)                                        |
| `GAUGE_ZONE_MODE`           | `multicolor` | Tick coloring: `multicolor` (zone colors) or `mono` (a single accent color, BMW-style)                                        |
| `GAUGE_ZONE_SAFE_COLOR`     | `#22c55e`    | Starting color of the safe zone                                                                                               |
| `GAUGE_ZONE_WARN_COLOR`     | `#eab308`    | Starting color of the warn zone                                                                                               |
| `GAUGE_ZONE_CRITICAL_COLOR` | `#dc2626`    | Starting color of the critical zone                                                                                           |
| `GAUGE_ACCENT_COLOR`        | `auto`       | Color of every tick when `GAUGE_ZONE_MODE=mono`; independent of `NEEDLE_COLOR`                                                |
| `GAUGE_NUMBER_COLOR`        | `auto`       | Color of the scale numbers and digits                                                                                         |
| `GAUGE_DIAL_COLOR`          | `auto`       | Color of the dial face                                                                                                        |
| `GAUGE_FONT_FAMILY`         | `auto`       | Font of the numbers and the readout: `auto` (style default) or a font family                                                  |

Each profile keeps its own copy of the zone colors once it is saved.

## Fine-grained design overrides

Every other part of the design is `auto` (the style's own look) until you set
it. Colors take a hex value like `#c0c0c0`.

| Variable                                                                                                                        | Part of the design                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GAUGE_BEZEL_LIGHT_COLOR`, `GAUGE_BEZEL_DARK_COLOR`                                                                             | The two tones of the bezel (the ring around the face); the light one is the scale ring of `digital`                                                                                                                                             |
| `GAUGE_TICK_COLOR`, `GAUGE_INNER_RING_COLOR`                                                                                    | Tick marks outside the warn zone; the thin ring inside the face / the arcs of `grandprix`                                                                                                                                                       |
| `GAUGE_MAJOR_TICK_COLOR`                                                                                                        | The numbered ticks (default: the tick color)                                                                                                                                                                                                    |
| `GAUGE_HUB_RING_COLOR`, `GAUGE_HUB_CAP_COLOR`, `GAUGE_NEEDLE_TAIL_COLOR`                                                        | Needle hub (ring and cap) and the needle tail                                                                                                                                                                                                   |
| `GAUGE_LABEL_COLOR`, `GAUGE_LABEL_FONT_FAMILY`                                                                                  | Color and font of the label (default: the same as the numbers)                                                                                                                                                                                  |
| `GAUGE_READOUT_BOX_COLOR`                                                                                                       | The box behind the count in `grandprix` (default: the color of the zone the count is in)                                                                                                                                                        |
| `GAUGE_GLOW_COLOR`                                                                                                              | The light behind the scale of `amber`                                                                                                                                                                                                           |
| `GAUGE_LABEL_TEXT`                                                                                                              | Label text (`auto` is the style's, e.g. `x1000`); write `\n` for a line break                                                                                                                                                                   |
| `GAUGE_SHOW_TICKS`, `GAUGE_SHOW_NUMBERS`, `GAUGE_SHOW_LABEL`, `GAUGE_SHOW_READOUT`, `GAUGE_SHOW_ZONE_SECTOR`, `GAUGE_SHOW_GLOW` | `true` or `false`: show or hide each element (the sector fills the red zone: a wedge in `american`; while it shows, the ticks keep their own color; in `grandprix` it is the yellow and red of the thick arc; the glow is the light of `amber`) |
| `GAUGE_LIT_COLOR`, `GAUGE_UNLIT_COLOR`                                                                                          | `jdm` segments below the warn zone, and unlit segments / the unlit part of the `digital` band                                                                                                                                                   |
| `GAUGE_LED_ON_COLOR`, `GAUGE_LED_OFF_COLOR`                                                                                     | `telemetry` shift lights                                                                                                                                                                                                                        |
| `GAUGE_GRADIENT_LOW_COLOR`, `GAUGE_GRADIENT_MID_COLOR`, `GAUGE_GRADIENT_HIGH_COLOR`                                             | `telemetry` bar-graph gradient                                                                                                                                                                                                                  |
| `GAUGE_CARD_COLOR`, `GAUGE_CARD_TEXT_COLOR`, `GAUGE_CARD_MUTED_COLOR`, `GAUGE_CARD_FONT_FAMILY`                                 | Background, texts and font of the cards (both views)                                                                                                                                                                                            |
| `GAUGE_BAR_TRACK_COLOR`, `GAUGE_PERCENTAGE_COLOR`, `GAUGE_PERCENTAGE_SHADOW_COLOR`                                              | Progress bar track and its percentage text                                                                                                                                                                                                      |

## Files the app writes

The app saves its own state in `.gdi_monitor_settings.json` in the project root:
profiles, the active profile, process names, remembered separate windows and the
window position. The file is ignored by git, so each machine keeps its own.
Delete it to start over from the `.env` values.
