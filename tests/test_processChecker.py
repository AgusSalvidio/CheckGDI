import unittest

from src.core.process import Process
from src.core.processChecker import ProcessChecker

CRITICAL = 300
COOLDOWN = 60


class FakeClock:
    def __init__(self, now=1000.0):
        self.now = now

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


class FakeContext:
    """Stands in for the application context: the edge to the processes, the .env and the notifier."""

    def __init__(self, countsByPid, notificationsEnabled=True, namesByPid=None):
        self.countsByPid = countsByPid
        self.notificationsEnabled = notificationsEnabled
        self.namesByPid = namesByPid or {}
        self.published = []

    def loadedProcesses(self):
        return [Process.composedOf(name="abt.exe", pid=pid) for pid in self.countsByPid]

    def gdiCountFor(self, process):
        return self.countsByPid[process.pid]

    def displayNameFor(self, process):
        return self.namesByPid.get(process.pid) or process.displayName()

    def notificationEnabled(self):
        return self.notificationsEnabled

    def gdiCriticalThreshold(self):
        return CRITICAL

    def notificationCooldown(self):
        return COOLDOWN

    def publish(self, event):
        self.published.append(event)


class ProcessCheckerTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()

    def checkerFor(self, context):
        return ProcessChecker.workingWith(context, clock=self.clock)

    def testReportsEachProcessWithItsCount(self):
        context = FakeContext({10: 120, 20: 80})

        results = self.checkerFor(context).checkAll()

        self.assertEqual([(10, 120), (20, 80)], [(process.pid, count) for process, count in results])

    def testSkipsProcessesWhoseCountCannotBeRead(self):
        context = FakeContext({10: None, 20: 80})

        results = self.checkerFor(context).checkAll()

        self.assertEqual([20], [process.pid for process, _ in results])

    def testDoesNotNotifyBelowTheCriticalThreshold(self):
        context = FakeContext({10: CRITICAL - 1})

        self.checkerFor(context).checkAll()

        self.assertEqual([], context.published)

    def testNotifiesExactlyAtTheCriticalThreshold(self):
        context = FakeContext({10: CRITICAL})

        self.checkerFor(context).checkAll()

        self.assertEqual(1, len(context.published))

    def testNotificationNamesTheProcessAndItsCount(self):
        context = FakeContext({10: 350})

        self.checkerFor(context).checkAll()

        message = context.published[0].message
        self.assertIn("PID 10", message)
        self.assertIn("350", message)

    def testNotificationUsesTheNameTheUserGaveTheProcess(self):
        context = FakeContext({10: 350, 20: 350}, namesByPid={10: "Caja 1"})

        self.checkerFor(context).checkAll()

        named, unnamed = (event.message for event in context.published)
        self.assertTrue(named.startswith("Caja 1 (PID 10)"), named)
        self.assertTrue(unnamed.startswith("abt.exe (PID 20)"), unnamed)

    def testDoesNotNotifyAgainWhileCoolingDown(self):
        context = FakeContext({10: 350})
        checker = self.checkerFor(context)
        checker.checkAll()

        self.clock.advance(COOLDOWN - 1)
        checker.checkAll()

        self.assertEqual(1, len(context.published))

    def testNotifiesAgainOnceTheCooldownHasPassed(self):
        context = FakeContext({10: 350})
        checker = self.checkerFor(context)
        checker.checkAll()

        self.clock.advance(COOLDOWN)
        checker.checkAll()

        self.assertEqual(2, len(context.published))

    def testEachProcessHasItsOwnCooldown(self):
        context = FakeContext({10: 350, 20: 400})

        self.checkerFor(context).checkAll()

        self.assertEqual(2, len(context.published))

    def testDoesNotNotifyWhenNotificationsAreDisabled(self):
        context = FakeContext({10: 350}, notificationsEnabled=False)

        self.checkerFor(context).checkAll()

        self.assertEqual([], context.published)


if __name__ == "__main__":
    unittest.main()
