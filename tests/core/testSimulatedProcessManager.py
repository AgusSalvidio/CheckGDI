import random
import unittest

from src.core.process import Process
from src.core.simulatedProcessManager import GDI_LIMIT, START_RANGE, LEAKING_STEPS, SimulatedProcessManager


class SimulatedProcessManagerTest(unittest.TestCase):
    def setUp(self):
        self.manager = SimulatedProcessManager(random.Random(7))

    def countsOver(self, process, polls):
        return [self.manager.gdiCountFor(process) for _ in range(polls)]

    def testRunsOneProcessForEachName(self):
        processes = self.manager.processesNamed(["abt", "bell"])

        self.assertEqual(["abt.exe", "bell.exe"], [process.name for process in processes])
        self.assertEqual(2, len({process.pid for process in processes}))

    def testSaysTheProcessesAreSimulated(self):
        process = self.manager.processesNamed(["abt"])[0]

        self.assertEqual("abt (simulated)", process.displayName())

    def testKeepsTheSamePidsOnEveryPoll(self):
        first = [process.pid for process in self.manager.processesNamed(["abt", "bell"])]

        self.assertEqual(first, [process.pid for process in self.manager.processesNamed(["abt", "bell"])])

    def testStartsWithALowCount(self):
        process, = self.manager.processesNamed(["abt"])

        self.assertTrue(START_RANGE[0] <= self.manager.gdiCountFor(process) <= START_RANGE[1])

    def testLeaksAsItRuns(self):
        process, = self.manager.processesNamed(["abt"])

        counts = self.countsOver(process, 100)

        self.assertGreater(counts[-1], counts[0] + 300)
        for before, after in zip(counts, counts[1:]):
            self.assertTrue(LEAKING_STEPS[0] <= after - before <= LEAKING_STEPS[1])

    def testStartsOverWhenItReachesTheLimit(self):
        process, = self.manager.processesNamed(["abt"])

        counts = self.countsOver(process, 3000)

        self.assertTrue(all(0 <= count < GDI_LIMIT for count in counts))
        self.assertTrue(any(after < before for before, after in zip(counts, counts[1:]) if before > GDI_LIMIT - 100))

    def testHasNoCountForAProcessItDoesNotRun(self):
        self.assertIsNone(self.manager.gdiCountFor(Process.composedOf(name="abt.exe", pid=1)))


if __name__ == "__main__":
    unittest.main()
