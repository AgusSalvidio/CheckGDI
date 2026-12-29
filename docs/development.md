# Development

[← Back to README](../README.md)

CheckGDI monitors Windows, but you can work on it from any OS. On Windows,
follow [Installation](installation.md). On Linux or macOS, see
[Working from Linux or macOS](#working-from-linux-or-macos) below.

## Working from Linux or macOS

GDI only exists on Windows, so anywhere else the app runs against **simulated
processes** instead of real ones. Everything else is the same app: cards,
gauges, colors, profiles, process names, separate windows and notifications.

### Setup

1. Install Tk for your system's Python, which most distributions package
   separately:

   | System                  | Command                            |
   | ----------------------- | ---------------------------------- |
   | Arch, Manjaro           | `sudo pacman -S tk`                |
   | Debian, Ubuntu          | `sudo apt install python3-tk`      |
   | Fedora                  | `sudo dnf install python3-tkinter` |
   | macOS (Homebrew Python) | `brew install python-tk`           |

2. Create the virtual environment and install the dependencies. `pywin32` is
   skipped outside Windows.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   python main.py
   ```

### What you get

- Each name in `PROCESS_NAMES` runs as one simulated process, shown as
  `<name> (simulated)`. It leaks: its GDI count climbs through the yellow and
  red zones until it reaches the 10,000 limit, then starts over. List several
  names (`PROCESS_NAMES=abt,bell`) to get several cards.
- The PIDs stay the same while the app runs, so process names and separate
  windows behave as they do on Windows.
- Notifications are sent through `notify-send`, which comes with most Linux
  desktops. Where it is missing, as on macOS, they are skipped.

Set `POLL_INTERVAL=1` in `.env` to watch it reach red in under a minute. The
**Testing** tab of the Settings window works the same on every OS.

So far this has been tried on Linux only.

## Running the tests

The tests use the standard library's `unittest`, so they need nothing beyond the
app's own dependencies, and they run on any OS. From the project root, with the
virtual environment active:

```cmd
python -m unittest discover -s tests -t .
```

To run a single test module:

```cmd
python -m unittest tests.core.testZones
```

## Project layout

```text
main.py                     Builds the ApplicationContext and the MonitorWindow
src/
  applicationContext.py     App state: processes, profiles, names, windows
  config/
    configManager.py        Reads every setting from .env
    settingsStore.py        Reads and writes .gdi_monitor_settings.json
  core/
    process.py              A monitored process (name, PID, executable, description)
    processManagers.py      Real processes on Windows, simulated elsewhere
    processManager.py       Finds processes by name and reads their GDI count (Win32)
    simulatedProcessManager.py  Leaking stand-in processes for other OSes
    processChecker.py       Polls every process, notifies past critical
    resultSources.py        Real processes or the Testing simulations
    refreshCycle.py         Keeps refreshing even when a refresh fails
    gaugeDesign.py          Everything a profile decides about how the gauge looks
    designAccess.py         Reads and changes single values of a design
    profiles.py             The saved designs by name, and the active one
    zones.py                The three color zones and the thresholds between them
    processLabels.py        Process names and suggestions for new instances
    windowContext.py        The own design of a separate window
    detachedWindows.py      The separate windows, and how many to reopen
  notifications/
    notifiableEvent.py      The contents of a notification
    notifiers.py            Picks tray balloons on Windows, notify-send elsewhere
    trayBalloonNotifier.py  Windows tray balloon notifications (pywin32)
    notifySendNotifier.py   Linux desktop notifications through notify-send
  ui/
    monitorWindow.py        The main window
    processWindow.py        A separate window for a single process
    windowSizes.py          The smallest size of each view, for both windows
    cards.py                Bar and gauge cards
    gaugeWidget.py          Draws the gauge of a design on a canvas
    gaugeStyles.py          The gauge styles there are
    needleStyles.py         The needle styles, each one an object that draws itself
    gauges/
      gaugeStyle.py         What every gauge style is, and the band and round ones
      analogGauge.py        The round dials with a bezel, drawn from a spec
      analogSpecs.py        The spec of each of those dials
      jdmGauge.py           One file for each of the other styles
      telemetryGauge.py
      digitalGauge.py
      grandPrixGauge.py
      look.py               A design seen by a style: resolves its "auto" values
      dialScale.py          The angle and position of each value on a round dial
      drawing.py            Small helpers: points, color blends, scale numbers
    reusingCanvas.py        Redraws reusing text items (slow on Linux)
    gaugeColors.py          The color each Settings swatch shows
    settingsDialog.py       The Settings window: navigation, Save and Cancel
    settings/
      settingsTab.py        What every tab is, and the rows that edit a design
      designTabs.py         Design, Needle, Zones, Scale & text, Bars & LEDs, Cards
      viewTab.py            One file for each of the other tabs
      profilesTab.py
      testingTab.py
    renameDialog.py         The process names window
    widgets.py              Themed buttons, fields, dropdowns and form rows
    toolButtons.py          The ⚙ and ✎ buttons
    palette.py              Base colors of the UI
tests/                      unittest suite, in folders that follow src/
assets/                     Logo
```

## How it fits together

- **`ApplicationContext`** is the single object the UI talks to. It keeps the
  profiles in `Profiles`, the separate windows in `DetachedWindows` and the
  process names in `ProcessLabels`, and writes them to disk. It delegates to a
  process manager, `ConfigManager`, `SettingsStore` and a notifier. All four can
  be passed in, which is how the tests replace the Win32 parts with fakes.
- **Platform**: the only Windows-specific code is reading GDI counts and
  executable descriptions (`ProcessManager`) and the tray balloons
  (`TrayBalloonNotifier`). `processManagerFor()` and `notifierFor()` pick them
  on Windows and the stand-ins anywhere else, and the Win32 modules are imported
  only where they are used, so every module loads on any OS.
- **Designs** are immutable `GaugeDesign` values. A value of `"auto"` means "the
  style's own default", resolved by `Look` both when drawing and for the
  swatches of the Settings window. Changing a setting replaces the design with a
  new one (`design.replacing(...)`).
- **Gauge styles** are objects that know their name, their own colors and how to
  draw themselves. To add a round dial with a bezel, add its spec to
  `analogSpecs.py`; for anything else, write a subclass of `RoundGauge` or
  `BandGauge`. Either way, list it in `GAUGE_STYLES`. Needles work the same way,
  in `needleStyles.py`.
- **Settings tabs** are objects too: a `SettingsTab` knows its name, whether it
  only applies to the gauge view, and which controls it shows. To add one, write
  a subclass and list it in `SettingsDialog`.
- **Profiles** are named designs stored in `.gdi_monitor_settings.json`; the
  active one gives the design in use, and there is always one. A profile saved
  by an older version is filled in from the `.env` design, so new settings never
  break an existing file.
- **Edit sessions**: opening the Settings window calls `beginEditSession()`,
  which snapshots the state and stops writing to disk. **Save** calls
  `commitEditSession()`; **Cancel** calls `cancelEditSession()` and restores the
  snapshot. Process names, separate windows and the window position are written
  straight to disk instead, outside any session.
- **Separate windows** get a `WindowContext`: it holds its own design and takes
  from the `ApplicationContext` only what a separate window needs: the scale,
  the view, the cards and the process names. PIDs change between runs, so
  `DetachedWindows` remembers how many instances of each executable had a
  window, and gives that many of them one again at startup.
- **Polling**: `MonitorWindow` asks `ResultSources` for a reading on every tick.
  A reading carries the results, an optional note for the footer (set while a
  simulation runs) and when to read again. The time a refresh takes counts
  towards that interval, so the Testing previews keep their pace. A refresh that
  fails shows the error in the footer, and `RefreshCycle` still schedules the
  next one.
- **Cards** are built once and then shown each new count (`card.show(count)`).
  They are only built again when something else they are made from changes: the
  processes, their names, the view or the design (`cards.layoutOf`). Rebuilding
  them on every reading made the previews stutter.

## Code style

- Names are camelCase, for methods and variables alike.
- Objects are built with intention-revealing class methods such as
  `Process.composedOf(...)` or `ProcessChecker.workingWith(...)`.
- Code, comments, UI text and documentation are written in English.
