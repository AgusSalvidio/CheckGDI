import sys

from src.notifications.notifySendNotifier import NotifySendNotifier


def notifierFor(platform: str = sys.platform):
    """Tray balloons on Windows, notify-send anywhere else."""
    if platform == "win32":
        # Imported only here: it needs pywin32, which is only installed on Windows.
        from src.notifications.trayBalloonNotifier import TrayBalloonNotifier
        return TrayBalloonNotifier()
    return NotifySendNotifier()
