import unittest

from src.notifications.notifiableEvent import NotifiableEvent
from src.notifications.notifySendNotifier import NotifySendNotifier


def alertWith(app_icon="", timeout=3):
    return NotifiableEvent.composedOf(
        title="GDI Alert", message="abt (PID 10): GDI count is 320", app_name="CheckGDI",
        app_icon=app_icon, timeout=timeout,
    )


def rightAway(task):
    task()


class RecordingRun:
    def __init__(self, error=None):
        self.commands = []
        self.error = error

    def __call__(self, command, **options):
        self.commands.append(command)
        if self.error:
            raise self.error


class NotifySendNotifierTest(unittest.TestCase):
    def testShowsTheEventWithNotifySend(self):
        run = RecordingRun()

        NotifySendNotifier(run=run, spawn=rightAway).publish(alertWith())

        self.assertEqual(
            [["notify-send", "--app-name", "CheckGDI", "--expire-time", "3000",
              "GDI Alert", "abt (PID 10): GDI count is 320"]],
            run.commands,
        )

    def testPassesTheIconWhenTheEventHasOne(self):
        command = NotifySendNotifier.commandFor(alertWith(app_icon="/icons/checkgdi.png"))

        self.assertEqual(["--icon", "/icons/checkgdi.png"], command[5:7])

    def testKeepsTheNotificationUpAtLeastOneSecond(self):
        command = NotifySendNotifier.commandFor(alertWith(timeout=0))

        self.assertEqual("1000", command[4])

    def testSkipsTheNotificationWhenNotifySendIsMissing(self):
        run = RecordingRun(error=FileNotFoundError("notify-send"))

        NotifySendNotifier(run=run, spawn=rightAway).publish(alertWith())

        self.assertEqual(1, len(run.commands))

    def testDoesNotWaitForNotifySend(self):
        spawned = []
        run = RecordingRun()

        NotifySendNotifier(run=run, spawn=spawned.append).publish(alertWith())

        self.assertEqual([], run.commands)
        spawned[0]()
        self.assertEqual(1, len(run.commands))


if __name__ == "__main__":
    unittest.main()
