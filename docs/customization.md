# Customization

[← Back to README](../README.md)

Everything on this page can be changed live from the ⚙ button, without
restarting. The same settings can be given starting values in `.env` (see
[Configuration](configuration.md)).

## View styles

| View    | Look                                                         |
| ------- | ------------------------------------------------------------ |
| `bars`  | A compact card per process with a progress bar               |
| `gauge` | An automotive tachometer per process, GDI count in thousands |

## Gauge styles

| Style       | Look                                                                                                            |
| ----------- | --------------------------------------------------------------------------------------------------------------- |
| `classic`   | Chrome-bezel analog dial, black face, white numbers; a BMW-style tachometer                                     |
| `retro`     | Vintage ivory face, thin bezel, serif numerals; a classic '60s car cluster                                      |
| `veglia`    | Black face with yellow markings, 0 at 3 o'clock, numbers in thousands (`x1000`)                                 |
| `ferrari`   | Red face with a wide sweep, 0 at 6 o'clock                                                                      |
| `aston`     | Gunmetal face, chrome bezel, thin needle, counter-clockwise scale                                               |
| `american`  | D-shaped silver housing, dark navy face, thin white numbers and a filled red sector over the red zone           |
| `amber`     | Pale face with black numbers, black bezel and an orange glow over the whole face                                |
| `german`    | Black face with a thick black bezel, white numbers and a bright orange needle                                   |
| `jdm`       | Horizontal bar of segments, no needle                                                                           |
| `telemetry` | Shift-light LEDs over a gradient bar graph, with a big readout                                                  |
| `digital`   | Modern TV race graphic: a blue ring with the scale around a green, yellow and red band that fills up, no needle |
| `grandprix` | Old TV race graphic: an open gray ring, silver needle with a red tip and the count in a box colored by zone     |

## Needle styles

These apply to the designs with a needle (`classic`, `retro`, `veglia`,
`ferrari`, `aston`, `american`, `amber`, `german`, `grandprix`). With **Auto**
each design uses its own: `slim` for `american` and `german`, `tipped` for
`grandprix`, `classic` for the rest.

| Style     | Look                                                                    |
| --------- | ----------------------------------------------------------------------- |
| `classic` | Tapered dagger blade with a counterweight tail                          |
| `sport`   | Two-tone racing blade: flat shaft and a bright wedge tip                |
| `twin`    | Slim double-rail pointer converging to a small diamond tip              |
| `line`    | Minimalist thin line ending in an accent dot                            |
| `slim`    | Slender tapered blade without a tail, like a motorcycle cluster         |
| `tipped`  | Broad blade with a tip in the accent color and a wedge as counterweight |

## The Settings window

The ⚙ button opens the Settings window, organized in tabs on the left. Every
color has its own color picker (**Pick**) and an **Auto** button that goes back
to the style's default.

| Tab              | What it changes                                                                                                                  |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| **View**         | Bars or gauge, and whether separate windows are reopened on start                                                                |
| **Profiles**     | Switch, create, rename and delete profiles (see below)                                                                           |
| **Design**       | Gauge style; dial, number, tick, major tick, bezel (both tones), inner-ring and glow colors; the font                            |
| **Needle**       | Needle style, color, tail color, hub (ring and cap) and thickness                                                                |
| **Zones**        | Multicolor or mono tick mode and its accent color; the yellow and red thresholds; the color of each zone                         |
| **Scale & text** | Label text, font and color; the readout box of `grandprix`; whether to show ticks, numbers, label, readout, zone sector and glow |
| **Bars & LEDs**  | Segment, band, LED and gradient colors of `jdm`, `telemetry` and `digital`                                                       |
| **Cards**        | Card background, text and font; progress bar track and percentage colors                                                         |
| **Testing**      | Simulated values to preview a design without a real process (see below)                                                          |

Design, Needle, Zones, Scale & text and Bars & LEDs only apply to the gauge
view, so they are disabled while the view is set to bars.

In a separate window, ⚙ only shows the tabs that belong to that window's own
design (Design, Needle, Zones, Scale & text, Bars & LEDs and Cards).

### Save and Cancel

Every change is previewed immediately, but nothing is written to disk until you
press **Save**. **Cancel**, or closing the window, throws away everything
changed since it was opened.

### Zones

`GAUGE_ZONE_MODE` (or the dropdown at the top of the **Zones** tab) switches
tick coloring between:

- `multicolor`: ticks take the safe, yellow and red zone colors.
- `mono`: every tick uses the accent color, regardless of the thresholds.

The thresholds and colors of the zones are a visual setting of each profile.
Notifications keep using `GDI_CRITICAL_THRESHOLD` from `.env`. **Auto** on a
zone color restores the `.env` value.

### Testing

The **Testing** tab lets you see a design in motion without waiting for a real
process:

- **Simulate values (automatic sweep)**: the gauge sweeps from zero to `GDI_MAX`
  and back.
- **Hold to raise the GDI count**: the value climbs while the button is held,
  and falls back to zero after you release it.
- **Lock to a fixed value**: holds the gauge at the value chosen on the slider.

While a simulation runs, the footer says so, and the card shows a simulated
process.

## Profiles

All design, needle, zone and color settings belong to a **profile**. The
**Profiles** tab lets you:

- Pick a profile from the list to preview its whole design.
- Rename the current profile.
- Create a new profile from the current design.
- Delete the current profile. At least one profile always remains.

As with any other change, nothing is saved until you press **Save**. Profiles
are stored in `.gdi_monitor_settings.json`, which is ignored by git, and survive
restarts.
