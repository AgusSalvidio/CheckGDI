# Usage

[← Back to README](../README.md)

Start the app from the project root, with the virtual environment active:

```cmd
python main.py
```

## The monitor window

A resizable, always-on-top window opens with one card for each running instance
of the processes listed in `PROCESS_NAMES`. Each card shows:

- **Description**: the human-readable name from the executable's version
  information, or the name you gave the process.
- **Executable name and PID**: to tell instances apart.
- **GDI count**: the current value, in its traffic-light color.
- **Progress bar** or **gauge**: proportional to `GDI_MAX`, depending on the
  view style.

The footer shows the time of the last refresh and the polling interval. The
window remembers its size and position between runs.

The two buttons in the header open the Settings window (⚙) and the process names
window (✎).

### Compact mode

When the gauge view shows a single process, the window drops its header, footer
and card title so the gauge fills it, and the ⚙ and ✎ buttons float in the
top-right corner. With a round style the window also stays square while you
resize it; the rectangular styles (`jdm` and `telemetry`) resize freely.
Separate windows use this layout whenever the gauge view is on.

## Traffic-light colors

| Color  | Meaning                                                   |
| ------ | --------------------------------------------------------- |
| Green  | GDI count below `GDI_WARN_THRESHOLD`                      |
| Yellow | Between `GDI_WARN_THRESHOLD` and `GDI_CRITICAL_THRESHOLD` |
| Red    | At or above `GDI_CRITICAL_THRESHOLD`                      |

In the gauge view, the zones can be changed per profile from the **Zones** tab
of the Settings window (see [Customization](customization.md#zones)).

## Notifications

When a process reaches `GDI_CRITICAL_THRESHOLD`, CheckGDI shows a desktop
notification with the process name, its PID and its GDI count. The same process
is not notified again until `NOTIFICATION_COOLDOWN` seconds have passed. Turn
notifications off with `NOTIFICATION_ENABLED=false`.

## Process names

The ✎ button opens a window where you can give each running process a name of
your own. The name is shown on its card and, when a window shows only that
process, as the window title in the taskbar and Alt-Tab.

A name belongs to that process while it runs. When a new instance of the same
executable starts, the last name used for it is offered with a **Use "…"**
button, so you can reuse it with one click.

## Separate windows

The ⧉ button on a card moves that process out of the group into a window of its
own.

- The new window starts with a copy of the current design. From then on, its own
  ⚙ button changes only that window (design, needle, zones, scale and text, bars
  and cards), without touching the main window or other separate windows.
- Closing the window puts the process back in the group.
- When every process has a window of its own, the main window says so.

### Remembering separate windows

The next time the app starts, the same number of instances of each executable
get their own window again, lowest PID first. Turn this off with **Remember
separate windows on start** in the **View** tab of the Settings window.

Process names and remembered windows are saved in `.gdi_monitor_settings.json`.
They are not part of a profile.
