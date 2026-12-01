# CheckGDI

<img src="assets/logos/logo.png" alt="Logo" width="200" height="100">

Real-time GDI object monitor for Windows. Displays a always-on-top window with traffic-light color coding per process, a progress bar, and optional desktop notifications when a critical threshold is reached.

## Quick links 🚀

- [Report a defect](https://github.com/AgusSalvidio/CheckGDI/issues/new?labels=Type%3A+Defect)
- [Request a feature](https://github.com/AgusSalvidio/CheckGDI/issues/new?labels=Type%3A+Feature)

---

## Requirements

- Windows (uses Win32 APIs)
- Python 3.10+

---

## Installation

### 1. Create the virtual environment

```cmd
cd CheckGDI
python -m venv .venv
```

### 2. Activate it

**cmd.exe**
```cmd
.venv\Scripts\activate.bat
```

**PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

> If PowerShell blocks `.ps1` execution, run first:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

---

## Configuration

Copy `.env.example` to `.env` and edit as needed:

| Variable                 | Default | Description                                                              |
|--------------------------|---------|--------------------------------------------------------------------------|
| `PROCESS_NAMES`          | `abt`   | Process names to monitor, comma-separated (partial match, case-insensitive) |
| `POLL_INTERVAL`          | `10`    | Seconds between each refresh                                             |
| `GDI_WARN_THRESHOLD`     | `100`   | Count at which the indicator turns yellow                                |
| `GDI_CRITICAL_THRESHOLD` | `300`   | Count at which the indicator turns red                                   |
| `GDI_MAX`                | `10000` | Windows GDI limit per process (used for the progress bar scale)         |
| `NOTIFICATION_ENABLED`   | `true`  | Enable desktop notifications when the critical threshold is reached      |
| `NOTIFICATION_COOLDOWN`  | `60`    | Minimum seconds between notifications for the same PID                  |
| `SHOW_BAR`               | `true`  | Show the progress bar under each process card                            |
| `SHOW_PERCENTAGE`        | `true`  | Show the percentage centered inside the bar (requires `SHOW_BAR=true`)  |
| `VIEW_STYLE`             | `bars`  | Visual style per card: `bars` (progress bar) or `gauge` (RPM-style dial, GDI in thousands) |
| `GAUGE_STYLE`            | `classic` | Tachometer design for the `gauge` view: `classic`, `retro`, `veglia`, `ferrari`, `aston`, `compact`, `american`, `amber`, `german`, `jdm`, `telemetry` or `digital` |
| `NEEDLE_STYLE`           | `classic` | Needle shape for the analog designs: `classic`, `sport`, `twin`, `line` or `slim`        |
| `NEEDLE_COLOR`           | `auto`  | Needle color override: `auto` (style default) or a hex color like `#ff6600`             |
| `GAUGE_ZONE_MODE`        | `multicolor` | Tick coloring: `multicolor` (zone colors) or `mono` (single accent color, BMW-style)  |
| `GAUGE_ZONE_SAFE_COLOR`, `GAUGE_ZONE_WARN_COLOR`, `GAUGE_ZONE_CRITICAL_COLOR` | `#22c55e`, `#eab308`, `#dc2626` | Starting colors of the three zones; each profile keeps its own copy |
| `GAUGE_ACCENT_COLOR`     | `auto`  | Accent color used by every tick when `GAUGE_ZONE_MODE=mono`, independent of `NEEDLE_COLOR` |
| `GAUGE_NUMBER_COLOR`     | `auto`  | Tick number / digit color override: `auto` (style default) or a hex color               |
| `GAUGE_DIAL_COLOR`       | `auto`  | Dial/face background color override: `auto` (style default) or a hex color              |
| `GAUGE_FONT_FAMILY`      | `auto`  | Font of the numbers and the readout: `auto` (style default) or a font family            |
| `NEEDLE_THICKNESS`       | `1.0`   | Needle thickness multiplier for the analog designs (0.5 thin .. 3.0 thick)               |

Every other part of the design is `auto` (the style's own look) until you set it. Colors take a hex value like `#c0c0c0`:

| Variable                                             | Part of the design                                          |
|------------------------------------------------------|-------------------------------------------------------------|
| `GAUGE_BEZEL_LIGHT_COLOR`, `GAUGE_BEZEL_DARK_COLOR`  | The two tones of the bezel (the ring around the face)       |
| `GAUGE_TICK_COLOR`, `GAUGE_INNER_RING_COLOR`         | Tick marks outside the warn zone; thin ring inside the face |
| `GAUGE_HUB_RING_COLOR`, `GAUGE_HUB_CAP_COLOR`, `GAUGE_NEEDLE_TAIL_COLOR` | Needle hub (ring and cap) and the needle tail   |
| `GAUGE_LABEL_COLOR`, `GAUGE_LABEL_FONT_FAMILY`       | Color and font of the label (default: the number's)         |
| `GAUGE_GLOW_COLOR`                                   | Light behind the scale of `compact` and `amber`             |
| `GAUGE_LIT_COLOR`, `GAUGE_UNLIT_COLOR`               | `jdm` segment while below the warn zone, and unlit segments / `digital` track |
| `GAUGE_LED_ON_COLOR`, `GAUGE_LED_OFF_COLOR`          | `telemetry` shift lights                                    |
| `GAUGE_GRADIENT_LOW_COLOR`, `GAUGE_GRADIENT_MID_COLOR`, `GAUGE_GRADIENT_HIGH_COLOR` | `telemetry` bar-graph gradient |
| `GAUGE_CARD_COLOR`, `GAUGE_CARD_TEXT_COLOR`, `GAUGE_CARD_MUTED_COLOR`, `GAUGE_CARD_FONT_FAMILY` | Background, texts and font of the cards |
| `GAUGE_BAR_TRACK_COLOR`, `GAUGE_PERCENTAGE_COLOR`, `GAUGE_PERCENTAGE_SHADOW_COLOR` | Progress bar track and its percentage text |
| `GAUGE_LABEL_TEXT`                                   | Label text (`auto` = the style's, e.g. `GDI x1000`); write `\n` for a line break |
| `GAUGE_MAJOR_STEPS`                                  | Number of numbered divisions of the scale, 2 to 20 (`0` = the style's own) |
| `GAUGE_SHOW_TICKS`, `GAUGE_SHOW_NUMBERS`, `GAUGE_SHOW_LABEL`, `GAUGE_SHOW_READOUT`, `GAUGE_SHOW_ZONE_SECTOR`, `GAUGE_SHOW_GLOW` | `true`/`false`: show or hide each element (the sector is the filled warn/critical wedge of `american`; the glow is the light of `compact` and `amber`) |

The warn and critical zones of the dial (colors **and** thresholds) are a visual setting of each profile. Notifications keep reading `GDI_CRITICAL_THRESHOLD` from `.env`.

To monitor multiple processes, use a comma-separated list:
```
PROCESS_NAMES=abt,hyperspace,bell
```

---

## Usage

With the virtual environment active:

```cmd
python main.py
```

A resizable, always-on-top window opens showing a card per process instance:

- **Description** — human-readable name read from the executable's version resource
- **exe name · PID** — subtitle for identification
- **GDI count** — current value in traffic-light color
- **Progress bar** — proportional to `GDI_MAX`, with optional percentage label
- **Footer** — timestamp of the last refresh and the configured interval

### Process names and separate windows

- **Names** — the ✎ button next to the ⚙ gear gives each process a free name, shown in its card and as the window title (taskbar and Alt-Tab). A name belongs to that process while it runs; when a new instance of the same executable shows up, the last name used for it is offered with one click.
- **Separate windows** — the ⧉ button on a card takes that process out of the group into a window of its own. It starts with a copy of the current design, and from then on its own ⚙ edits only that window (design, needle, zones, scale and texts, bars and cards), without touching the group or other windows. Closing the window puts the process back in the group.
- **Remembering** — the next time the app opens, the same number of instances of each executable get their own window again (lowest PID first). Turn it off with "Recordar ventanas sueltas al abrir" in the Vista tab.

Names and the remembered windows are stored in `.gdi_monitor_settings.json` and are not part of a profile.

### View styles

Set `VIEW_STYLE=gauge` to switch every card from the progress bar to an automotive tachometer. Pick the full dashboard design with `GAUGE_STYLE`:

| Style       | Look                                                                                 |
|-------------|----------------------------------------------------------------------------------------|
| `classic`   | Chrome-bezel analog dial, black face, white numbers — reference BMW-style tachometer   |
| `retro`     | Vintage ivory face, thin bezel, serif numerals — classic '60s car cluster              |
| `veglia`    | Black face with yellow markings, 0 at 3 o'clock, numbers in thousands (`x1000`)        |
| `ferrari`   | Red face with a wide sweep, 0 at 6 o'clock                                             |
| `aston`     | Gunmetal face, chrome bezel, thin needle, counter-clockwise scale                      |
| `compact`   | Wide silver bezel, black face cut flat at the bottom, red tick ring and red glow around the hub |
| `american`  | Silver housing, dark navy face, thin white numbers and a filled red sector over the danger zone |
| `amber`     | Pale face with black numbers, black bezel and an orange glow over the whole face        |
| `german`    | Black face with a thick black bezel, white numbers and a bright orange needle           |
| `jdm`       | Horizontal bar of segments, no needle                                                  |
| `telemetry` | Shift-light LEDs over a gradient bar-graph, big readout                                |
| `digital`   | Modern LCD progress ring with a big digital readout, no needle                         |

For the analog designs, pick the needle look with `NEEDLE_STYLE`:

| Style     | Look                                                            |
|-----------|------------------------------------------------------------------|
| `classic` | Tapered dagger blade with a counterweight tail                   |
| `sport`   | Two-tone racing blade: flat shaft + bright wedge tip              |
| `twin`    | Slim double-rail pointer converging to a small diamond tip        |
| `line`    | Minimalist thin line ending in an accent dot                     |
| `slim`    | Slender tapered blade without a tail, like a motorcycle cluster   |

`VIEW_STYLE`, `GAUGE_STYLE` and `NEEDLE_STYLE` can all be changed live from the ⚙ button in the app, without restarting. That popup is organized into side tabs (Vista, Perfiles, Diseño, Aguja, Zonas, Escala y textos, Barras y LEDs, Tarjetas, Pruebas) — click a tab on the left to switch sections.

Every part of the design can be set from the ⚙ button, each color with its own color picker and an "Auto" reset to the style default:

- **Diseño** — the tachometer design, dial, number, tick, bezel (both tones) and inner-ring colors, and the font.
- **Aguja** — the needle style, color, tail color, hub (ring and cap) and thickness.
- **Zonas** — the multicolor/mono tick mode and its accent color, the two thresholds (yellow from, red from) and the color of each of the three zones. "Auto" restores the `.env` value.
- **Escala y textos** — the label text, font and color, how many divisions the scale has, and whether to show the ticks, numbers, label and readout.
- **Barras y LEDs** — the segment, LED and gradient colors of `jdm`, `telemetry` and `digital`.
- **Tarjetas** — background, text and font of the cards, and the track and percentage colors of the progress bar.

`GAUGE_ZONE_MODE` switches the tick coloring between `multicolor` (the three zone colors) and `mono` (every tick uses the accent color above, regardless of threshold).

Every change in the settings popup is previewed instantly on the gauge but is **not** written to disk until you press **Guardar** — press **Cancelar** (or close the popup) to discard everything done since it was opened and go back to the last saved state.

#### Profiles

All of the gauge design/needle/color settings above belong to a **profile**, shown in the "Perfiles" tab. Selecting a profile previews its whole combination instantly; use "Crear" to save the current combination under a new profile name, and "Eliminar perfil actual" to remove it (at least one profile always remains). None of this is persisted until you press the dialog's **Guardar** button. Profiles are stored locally in `.gdi_monitor_settings.json` (gitignored) and survive restarts.


### Traffic-light colors

| Color  | Meaning                                                    |
|--------|------------------------------------------------------------|
| Green  | GDI count below `GDI_WARN_THRESHOLD`                    |
| Yellow | Between `GDI_WARN_THRESHOLD` and `GDI_CRITICAL_THRESHOLD` |
| Red    | At or above `GDI_CRITICAL_THRESHOLD`                    |

---

## Tests

Tests use the standard library `unittest`, so they need no extra dependency. From the project root, with the virtual environment active:

```cmd
python -m unittest discover -s tests
```

---

## License 📋

- The code is licensed under [MIT](LICENSE).
- The documentation is licensed under [CC BY-SA 4.0](http://creativecommons.org/licenses/by-sa/4.0/).
