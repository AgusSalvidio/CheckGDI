import unittest

from src.applicationContext import ApplicationContext
from src.config.configManager import ConfigManager
from src.core.process import Process
from src.ui import cards

ABT = Process.composedOf(name="abt.exe", pid=10, description="ABT")
BELL = Process.composedOf(name="bell.exe", pid=20, description="Bell")


class InMemorySettingsStore:
    def __init__(self):
        self.stored = {}

    def load(self):
        return dict(self.stored)

    def save(self, values):
        self.stored = dict(values)


class SilentNotifier:
    def publish(self, event):
        pass


class NoProcesses:
    def processesNamed(self, names):
        return []

    def gdiCountFor(self, process):
        return None


def contextWith(**environment):
    return ApplicationContext(
        processManager=NoProcesses(), configManager=ConfigManager(environment=environment),
        notifier=SilentNotifier(), settingsStore=InMemorySettingsStore(),
    )


class CardLayoutTest(unittest.TestCase):
    def testStaysTheSameForTheSameProcesses(self):
        context = contextWith()

        self.assertEqual(cards.layoutOf(context, [ABT, BELL]), cards.layoutOf(context, [ABT, BELL]))

    def testChangesWhenTheProcessesChange(self):
        context = contextWith()

        self.assertNotEqual(cards.layoutOf(context, [ABT, BELL]), cards.layoutOf(context, [ABT]))

    def testChangesWhenAProcessIsRenamed(self):
        context = contextWith()
        before = cards.layoutOf(context, [ABT])

        context.renameProcess(ABT, "Billing")

        self.assertNotEqual(before, cards.layoutOf(context, [ABT]))

    def testChangesWhenTheDesignChanges(self):
        context = contextWith()
        before = cards.layoutOf(context, [ABT])

        context.setGaugeStyle("retro")

        self.assertNotEqual(before, cards.layoutOf(context, [ABT]))

    def testChangesWhenTheViewChanges(self):
        context = contextWith(VIEW_STYLE="bars")
        before = cards.layoutOf(context, [ABT])

        context.setViewStyle("gauge")

        self.assertNotEqual(before, cards.layoutOf(context, [ABT]))


if __name__ == "__main__":
    unittest.main()
