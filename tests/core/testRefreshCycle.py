import unittest

from src.core.refreshCycle import RefreshCycle

FALLBACK_MS = 10000


class Window:
    """Stands in for the monitor window: what it was asked to schedule and which errors it showed."""

    def __init__(self, refresh):
        self.scheduled = []
        self.errors = []
        self.cycle = RefreshCycle(
            refresh=refresh, schedule=self.scheduled.append, showError=self.errors.append,
            fallbackIntervalMs=lambda: FALLBACK_MS,
        )


def failing():
    raise ValueError("invalid literal for int() with base 16: 'bl'")


class RefreshCycleTest(unittest.TestCase):
    def testSchedulesTheNextRefreshWhenTheRefreshAsksForIt(self):
        window = Window(refresh=lambda: 30)

        window.cycle.run()

        self.assertEqual([30], window.scheduled)
        self.assertEqual([], window.errors)

    def testSchedulesNothingWhenTheRefreshAsksForNoOther(self):
        window = Window(refresh=lambda: None)

        window.cycle.run()

        self.assertEqual([], window.scheduled)

    def testAFailedRefreshStillSchedulesTheNextOne(self):
        window = Window(refresh=failing)

        window.cycle.run()

        self.assertEqual([FALLBACK_MS], window.scheduled)

    def testAFailedRefreshShowsWhatWentWrong(self):
        window = Window(refresh=failing)

        window.cycle.run()

        self.assertEqual(1, len(window.errors))
        self.assertIn("invalid literal", window.errors[0])

    def testKeepsRefreshingAfterAFailure(self):
        outcomes = iter([failing, lambda: 30])
        window = Window(refresh=lambda: next(outcomes)())

        window.cycle.run()
        window.cycle.run()

        self.assertEqual([FALLBACK_MS, 30], window.scheduled)
        self.assertEqual(1, len(window.errors))


if __name__ == "__main__":
    unittest.main()
