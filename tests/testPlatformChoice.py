import unittest

from src.core.processManager import ProcessManager
from src.core.processManagers import processManagerFor
from src.core.simulatedProcessManager import SimulatedProcessManager
from src.notifications.notifiers import notifierFor
from src.notifications.notifySendNotifier import NotifySendNotifier


class ProcessManagerForTest(unittest.TestCase):
    def testReadsTheRealProcessesOnWindows(self):
        self.assertIsInstance(processManagerFor("win32"), ProcessManager)

    def testSimulatesTheProcessesOnLinux(self):
        self.assertIsInstance(processManagerFor("linux"), SimulatedProcessManager)


class NotifierForTest(unittest.TestCase):
    def testNotifiesThroughNotifySendOnLinux(self):
        self.assertIsInstance(notifierFor("linux"), NotifySendNotifier)


if __name__ == "__main__":
    unittest.main()
