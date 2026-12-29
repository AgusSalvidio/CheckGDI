# Installation

[← Back to README](../README.md)

## Requirements

- Windows. CheckGDI reads GDI counts through the Win32 API.
- Python 3.10 or newer.

To work on the code from Linux or macOS, see
[Development](development.md#working-from-linux-or-macos).

## 1. Get the code

```cmd
git clone https://github.com/AgusSalvidio/CheckGDI.git
cd CheckGDI
```

## 2. Create a virtual environment

```cmd
python -m venv .venv
```

## 3. Activate it

### cmd.exe

```cmd
.venv\Scripts\activate.bat
```

### PowerShell

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell refuses to run `.ps1` scripts, allow them for your user first:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 4. Install the dependencies

```cmd
pip install -r requirements.txt
```

| Package         | Used for                                                                              |
| --------------- | ------------------------------------------------------------------------------------- |
| `psutil`        | Finding the running processes by name                                                 |
| `python-dotenv` | Loading the settings from `.env`                                                      |
| `pywin32`       | Desktop notifications and reading executable descriptions (installed on Windows only) |

## 5. Create your configuration

```cmd
copy .env.example .env
```

Edit `.env` and set at least `PROCESS_NAMES`. See
[Configuration](configuration.md) for every option.

## 6. Run it

With the virtual environment active:

```cmd
python main.py
```

Next: [Usage](usage.md).
