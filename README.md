# CheckGDI

![CheckGDI logo](assets/logos/logo.png)

[![CI](https://github.com/AgusSalvidio/CheckGDI/actions/workflows/ci.yml/badge.svg)](https://github.com/AgusSalvidio/CheckGDI/actions/workflows/ci.yml)
[![Markdown Lint](https://github.com/AgusSalvidio/CheckGDI/actions/workflows/markdown-lint.yml/badge.svg)](https://github.com/AgusSalvidio/CheckGDI/actions/workflows/markdown-lint.yml)

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-informational)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-informational)](LICENSE)

Real-time GDI object monitor for Windows. CheckGDI watches the processes you
choose and shows how many GDI objects each one holds, in an always-on-top window
with traffic-light colors, so a GDI leak is visible long before the process hits
the 10,000-object limit and starts failing to draw.

## Features

- **Live GDI count per process**: every instance of the processes you name,
  refreshed on a configurable interval.
- **Traffic-light colors**: green, yellow and red against thresholds you set.
- **Two views**: a compact progress bar per process, or an automotive-style
  tachometer with eight dashboard designs and five needle styles.
- **Desktop notifications** when a process reaches the critical threshold, with
  a cooldown so they don't pile up.
- **Fully customizable look**: every color, font and dial element can be changed
  from the app, and saved as named profiles.
- **Process names and separate windows**: give a process a name of your own, or
  move it out to a window of its own with its own design.

## Quick start

Requires Windows and Python 3.10 or newer.

```cmd
git clone https://github.com/AgusSalvidio/CheckGDI.git
cd CheckGDI
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
copy .env.example .env
python main.py
```

Set `PROCESS_NAMES` in `.env` to the processes you want to watch before starting
the app.

Working on the code from Linux or macOS? The app runs there with simulated
processes: see [Development](docs/development.md#working-from-linux-or-macos).

## Documentation

| Guide                                  | What it covers                                                                |
| -------------------------------------- | ----------------------------------------------------------------------------- |
| [Installation](docs/installation.md)   | Virtual environment, dependencies, PowerShell notes                           |
| [Configuration](docs/configuration.md) | Every `.env` variable and its default                                         |
| [Usage](docs/usage.md)                 | The monitor window, colors, notifications, process names and separate windows |
| [Customization](docs/customization.md) | View and gauge styles, needles, the Settings window and profiles              |
| [Development](docs/development.md)     | Running the tests and how the code is organized                               |

## Contributing

- [Report a defect](https://github.com/AgusSalvidio/CheckGDI/issues/new?labels=Type%3A+Defect)
- [Request a feature](https://github.com/AgusSalvidio/CheckGDI/issues/new?labels=Type%3A+Feature)

## License

- The code is licensed under [MIT](LICENSE).
- The documentation is licensed under
  [CC BY-SA 4.0](http://creativecommons.org/licenses/by-sa/4.0/).
