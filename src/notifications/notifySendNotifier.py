import subprocess
import threading

NOTIFY_SEND_TIMEOUT = 10


def _inBackground(task) -> None:
    threading.Thread(target=task, daemon=True).start()


class NotifySendNotifier:
    """Shows desktop notifications on Linux through notify-send, which comes with libnotify on every
    major desktop. Without notify-send there is nothing to show them with, so they are skipped."""

    def __init__(self, run=subprocess.run, spawn=_inBackground):
        self._run = run
        self._spawn = spawn

    def publish(self, event) -> None:
        self._spawn(lambda: self._show(event))

    def _show(self, event) -> None:
        try:
            self._run(self.commandFor(event), check=False, timeout=NOTIFY_SEND_TIMEOUT)
        except (OSError, subprocess.SubprocessError):
            pass

    @staticmethod
    def commandFor(event) -> list[str]:
        command = ["notify-send", "--app-name", event.app_name, "--expire-time", str(max(event.timeout, 1) * 1000)]
        if event.app_icon:
            command += ["--icon", event.app_icon]
        return command + [event.title, event.message]
