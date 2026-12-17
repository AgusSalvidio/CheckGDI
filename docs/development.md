# Development

[← Back to README](../README.md)

## Running the tests

The tests use the standard library's `unittest`, so they need nothing beyond the app's own dependencies. From the project root, with the virtual environment active:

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
    processManager.py       Finds processes by name and reads their GDI count (Win32)
    processChecker.py       Polls every process and sends notifications past the critical threshold
    resultSources.py        Where the numbers come from: real processes or the Testing simulations
    gaugeDesign.py          Everything a profile decides about how the gauge looks
    designAccess.py         Reads and changes single values of a design
    zones.py                The three color zones and the thresholds between them
    processLabels.py        User-given process names and the suggestions for new instances
    windowContext.py        The own design of a separate window
  notifications/
    notifiableEvent.py      The contents of a notification
    notifier.py             Windows tray balloon notifications (pywin32)
  ui/
    monitorWindow.py        The main window
    processWindow.py        A separate window for a single process
    cards.py                Bar and gauge cards
    gaugeWidget.py          Drawing of every gauge style and needle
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

- **`ApplicationContext`** is the single object the UI talks to. It owns the active design, the profiles, the process names and the separate windows, and delegates to `ProcessManager`, `ConfigManager`, `SettingsStore` and the notifier. All four can be passed in, which is how the tests replace the Win32 parts with fakes.
- **Designs** are immutable `GaugeDesign` values. A value of `"auto"` means "the style's own default", resolved at draw time by `gaugeColors`. Changing a setting replaces the design with a new one (`design.replacing(...)`).
- **Profiles** are named designs stored in `.gdi_monitor_settings.json`. A profile saved by an older version is filled in from the `.env` design, so new settings never break an existing file.
- **Edit sessions**: opening the Settings window calls `beginEditSession()`, which snapshots the state and stops writing to disk. **Save** calls `commitEditSession()`; **Cancel** calls `cancelEditSession()` and restores the snapshot. Process names, separate windows and the window position are written straight to disk instead, outside any session.
- **Separate windows** get a `WindowContext`: it holds its own design and forwards everything else to the `ApplicationContext`.
- **Polling**: `MonitorWindow` asks `ResultSources` for a reading on every tick. A reading carries the results, an optional note for the footer (set while a simulation runs) and when to read again.

## Code style

- Names are camelCase, for methods and variables alike.
- Objects are built with intention-revealing class methods such as `Process.composedOf(...)` or `ProcessChecker.workingWith(...)`.
- Code, comments, UI text and documentation are written in English.
