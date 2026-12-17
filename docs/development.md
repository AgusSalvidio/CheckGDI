# Development

[← Back to README](../README.md)

CheckGDI monitors Windows, but you can work on it from any OS. On Windows, follow [Installation](installation.md). On Linux or macOS, see [Working from Linux or macOS](#working-from-linux-or-macos) below.

## Working from Linux or macOS

GDI only exists on Windows, so anywhere else the app runs against **simulated processes** instead of real ones. Everything else is the same app: cards, gauges, colors, profiles, process names, separate windows and notifications.

### Setup

1. Install Tk for your system's Python, which most distributions package separately:

   | System                  | Command                              |
   |-------------------------|--------------------------------------|
   | Arch, Manjaro           | `sudo pacman -S tk`                  |
   | Debian, Ubuntu          | `sudo apt install python3-tk`        |
   | Fedora                  | `sudo dnf install python3-tkinter`   |
   | macOS (Homebrew Python) | `brew install python-tk`             |

2. Create the virtual environment and install the dependencies. `pywin32` is skipped outside Windows.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   python main.py
   ```

### What you get

- Each name in `PROCESS_NAMES` runs as one simulated process, shown as `<name> (simulated)`. It leaks: its GDI count climbs through the yellow and red zones until it reaches the 10,000 limit, then starts over. List several names (`PROCESS_NAMES=abt,bell`) to get several cards.
- The PIDs stay the same while the app runs, so process names and separate windows behave as they do on Windows.
- Notifications are sent through `notify-send`, which comes with most Linux desktops. Where it is missing, as on macOS, they are skipped.

Set `POLL_INTERVAL=1` in `.env` to watch it reach red in under a minute. The **Testing** tab of the Settings window works the same on every OS.

So far this has been tried on Linux only.

## Running the tests

The tests use the standard library's `unittest`, so they need nothing beyond the app's own dependencies, and they run on any OS. From the project root, with the virtual environment active:

```cmd
python -m unittest discover -s tests
```

To run a single test module:

```cmd
python -m unittest tests.test_zones
```

## Project layout

```
main.py                     Entry point: builds the ApplicationContext and opens the MonitorWindow
src/
  applicationContext.py     The application state: processes, profiles, names, separate windows
  config/
    configManager.py        Reads every setting from .env
    settingsStore.py        Reads and writes .gdi_monitor_settings.json
  core/
    process.py              A monitored process (name, PID, executable, description)
    processManagers.py      Picks the real processes on Windows, simulated ones elsewhere
    processManager.py       Finds processes by name and reads their GDI count (Win32)
    simulatedProcessManager.py  Steady and leaking stand-in processes for other OSes
    processChecker.py       Polls every process and sends notifications past the critical threshold
    resultSources.py        Where the numbers come from: real processes or the Testing simulations
    gaugeDesign.py          Everything a profile decides about how the gauge looks
    designAccess.py         Reads and changes single values of a design
    zones.py                The three color zones and the thresholds between them
    processLabels.py        User-given process names and the suggestions for new instances
    windowContext.py        The own design of a separate window
  notifications/
    notifiableEvent.py      The contents of a notification
    notifiers.py            Picks tray balloons on Windows, notify-send elsewhere
    trayBalloonNotifier.py  Windows tray balloon notifications (pywin32)
    notifySendNotifier.py   Linux desktop notifications through notify-send
  ui/
    monitorWindow.py        The main window
    processWindow.py        A separate window for a single process
    cards.py                Bar and gauge cards
    gaugeWidget.py          Drawing of every gauge style and needle
    reusingCanvas.py        Redraws a gauge keeping its text items, which are slow to create on Linux
    gaugeColors.py          Resolves "auto" colors and fonts to the style's defaults
    settingsDialog.py       The Settings window and its tabs
    renameDialog.py         The process names window
    widgets.py              Reusable form rows: color pickers, dropdowns, sliders
    toolButtons.py          The ⚙ and ✎ buttons
    palette.py              Base colors of the UI
tests/                      unittest suite
assets/                     Logo
```

## How it fits together

- **`ApplicationContext`** is the single object the UI talks to. It owns the active design, the profiles, the process names and the separate windows, and delegates to a process manager, `ConfigManager`, `SettingsStore` and a notifier. All four can be passed in, which is how the tests replace the Win32 parts with fakes.
- **Platform**: the only Windows-specific code is reading GDI counts and executable descriptions (`ProcessManager`) and the tray balloons (`TrayBalloonNotifier`). `processManagerFor()` and `notifierFor()` pick them on Windows and the stand-ins anywhere else, and the Win32 modules are imported only where they are used, so every module loads on any OS.
- **Designs** are immutable `GaugeDesign` values. A value of `"auto"` means "the style's own default", resolved at draw time by `gaugeColors`. Changing a setting replaces the design with a new one (`design.replacing(...)`).
- **Profiles** are named designs stored in `.gdi_monitor_settings.json`. A profile saved by an older version is filled in from the `.env` design, so new settings never break an existing file.
- **Edit sessions**: opening the Settings window calls `beginEditSession()`, which snapshots the state and stops writing to disk. **Save** calls `commitEditSession()`; **Cancel** calls `cancelEditSession()` and restores the snapshot. Process names, separate windows and the window position are written straight to disk instead, outside any session.
- **Separate windows** get a `WindowContext`: it holds its own design and forwards everything else to the `ApplicationContext`.
- **Polling**: `MonitorWindow` asks `ResultSources` for a reading on every tick. A reading carries the results, an optional note for the footer (set while a simulation runs) and when to read again. The time a refresh takes counts towards that interval, so the Testing previews keep their pace.
- **Cards** are built once and then shown each new count (`card.show(count)`). They are only built again when something else they are made from changes: the processes, their names, the view or the design (`cards.layoutOf`). Rebuilding them on every reading made the previews stutter.

## Code style

- Names are camelCase, for methods and variables alike.
- Objects are built with intention-revealing class methods such as `Process.composedOf(...)` or `ProcessChecker.workingWith(...)`.
- Code, comments, UI text and documentation are written in English.
