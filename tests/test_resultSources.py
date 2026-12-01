import unittest

from src.core.process import Process
from src.core.resultSources import ResultSources

GDI_MAX = 1000
POLL_MS = 10000
REAL = [(Process.composedOf(name="abt.exe", pid=7), 42)]


def sources():
    return ResultSources(live=lambda: REAL, pollIntervalMs=lambda: POLL_MS, gdiMax=lambda: GDI_MAX)


def counts(reading):
    return [count for _, count in reading.results]


class LiveTest(unittest.TestCase):
    def testReadsTheRealProcessesAndRefreshesEveryPollInterval(self):
        reading = sources().read()

        self.assertEqual(REAL, reading.results)
        self.assertEqual(POLL_MS, reading.intervalMs)
        self.assertIsNone(reading.note)


class DemoTest(unittest.TestCase):
    def testSweepsUpAndBouncesBackAtTheEnds(self):
        demo = sources()
        demo.setDemo(True)

        climbing = [counts(demo.read())[0] for _ in range(50)]
        falling = [counts(demo.read())[0] for _ in range(50)]

        self.assertEqual(1000, max(climbing))
        self.assertEqual(sorted(climbing), climbing)
        self.assertEqual(sorted(falling, reverse=True), falling)
        self.assertEqual(0, falling[-1])

    def testShowsASimulatedProcessAndRefreshesFast(self):
        demo = sources()
        demo.setDemo(True)

        reading = demo.read()

        self.assertEqual("demo.exe", reading.results[0][0].name)
        self.assertEqual(120, reading.intervalMs)
        self.assertEqual("modo de prueba · valores simulados", reading.note)

    def testTurningItOnAgainRestartsFromZero(self):
        demo = sources()
        demo.setDemo(True)
        for _ in range(10):
            demo.read()

        demo.setDemo(True)

        self.assertEqual([20], counts(demo.read()))

    def testTurningItOffGoesBackToTheRealProcesses(self):
        demo = sources()
        demo.setDemo(True)
        demo.setDemo(False)

        self.assertEqual(REAL, demo.read().results)
        self.assertFalse(demo.demoActive())


class HoldRevTest(unittest.TestCase):
    def testClimbsWhileHeldAndDecaysAfterReleaseUntilItEnds(self):
        held = sources()
        held.startHoldRev()
        climbing = [counts(held.read())[0] for _ in range(5)]
        held.stopHoldRev()
        decaying = []
        for _ in range(60):
            reading = held.read()
            if reading.results == REAL:
                break
            decaying.append(counts(reading)[0])
        else:
            self.fail("the held rev never ended")

        self.assertEqual(sorted(climbing), climbing)
        self.assertGreater(climbing[-1], 0)
        self.assertEqual(sorted(decaying, reverse=True), decaying)
        self.assertEqual(0, decaying[-1])

    def testRefreshesFastAndSaysHowToUseIt(self):
        held = sources()
        held.startHoldRev()

        reading = held.read()

        self.assertEqual(60, reading.intervalMs)
        self.assertEqual("modo de prueba · mantené presionado para acelerar", reading.note)

    def testItWinsOverEveryOtherSource(self):
        held = sources()
        held.setDemo(True)
        held.setFixed(True, 500)
        held.startHoldRev()

        self.assertEqual(30, counts(held.read())[0])

    def testPressingAgainWhileItDecaysKeepsTheCurrentValue(self):
        held = sources()
        held.startHoldRev()
        for _ in range(5):
            held.read()
        held.stopHoldRev()
        held.read()

        held.startHoldRev()

        self.assertEqual(int(GDI_MAX * (0.15 - 0.015 + 0.03)), counts(held.read())[0])

    def testItIsActiveFromTheFirstPressUntilItEnds(self):
        held = sources()
        self.assertFalse(held.holdRevActive())

        held.startHoldRev()
        self.assertTrue(held.holdRevActive())
        held.stopHoldRev()
        while held.holdRevActive():
            held.read()

        self.assertEqual(REAL, held.read().results)

    def testAfterTheLastTickTheReadingAlreadyDescribesTheNextSource(self):
        held = sources()
        held.setFixed(True, 500)
        held.startHoldRev()
        held.stopHoldRev()

        reading = held.read()

        self.assertEqual("modo de prueba · valor fijo simulado", reading.note)
        self.assertIsNone(reading.intervalMs)


class FixedTest(unittest.TestCase):
    def testShowsTheFixedValueAndDoesNotRefreshByItself(self):
        fixed = sources()
        fixed.setFixed(True, 777)

        reading = fixed.read()

        self.assertEqual([777], counts(reading))
        self.assertIsNone(reading.intervalMs)
        self.assertEqual("modo de prueba · valor fijo simulado", reading.note)

    def testItWinsOverDemo(self):
        fixed = sources()
        fixed.setDemo(True)
        fixed.setFixed(True, 5)

        self.assertEqual([5], counts(fixed.read()))

    def testItKeepsTheChosenValueWhileOff(self):
        fixed = sources()
        fixed.setFixed(False, 300)

        self.assertEqual((False, 300), fixed.fixed())
        self.assertEqual(REAL, fixed.read().results)


if __name__ == "__main__":
    unittest.main()
