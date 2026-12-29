from dataclasses import dataclass

from src.core.process import Process

# Small steps at short intervals keep the needle moving smoothly instead of jumping.
DEMO_STEP = 0.005  # fraction of gdiMax the simulated needle advances per tick
DEMO_INTERVAL_MS = 30
HOLD_INTERVAL_MS = 30
HOLD_STEP = 0.015  # fraction of gdiMax the held-rev simulation advances per tick while held
HOLD_DECAY_STEP = 0.0075  # fraction of gdiMax the held-rev simulation falls per tick after release

HOLD_NOTE = "test mode · hold the button to rev up"
FIXED_NOTE = "test mode · fixed simulated value"
DEMO_NOTE = "test mode · simulated values"


@dataclass(frozen=True)
class Reading:
    """What to show now, why (`note` is None for real readings) and when to read again (None = never).
    `simulated` says whether these results come from a preview, even when the note already describes the
    real readings that follow (the last tick of a held rev)."""

    results: list[tuple[Process, int]]
    note: str | None
    intervalMs: int | None
    simulated: bool


class ResultSources:
    """Where the monitor window gets its numbers from: the real processes, or one of the preview
    simulations of the settings dialog (held rev > fixed value > demo sweep > real)."""

    def __init__(self, live, pollIntervalMs, gdiMax):
        self._live = live
        self._pollIntervalMs = pollIntervalMs
        self._gdiMax = gdiMax
        self._demoActive = False
        self._demoPct = 0.0
        self._demoDirection = 1
        self._holdActive = False
        self._holdPressed = False
        self._holdPct = 0.0
        self._fixedActive = False
        self._fixedValue = 0

    def read(self) -> Reading:
        """Takes the next reading. The note and interval describe the source in force afterwards,
        because a held rev ends on its own in the middle of a read."""
        simulated = self._holdActive or self._fixedActive or self._demoActive
        results = self._results()
        if self._holdActive:
            return Reading(results, HOLD_NOTE, HOLD_INTERVAL_MS, simulated)
        if self._fixedActive:
            return Reading(results, FIXED_NOTE, None, simulated)
        if self._demoActive:
            return Reading(results, DEMO_NOTE, DEMO_INTERVAL_MS, simulated)
        return Reading(results, None, self._pollIntervalMs(), simulated)

    def _results(self) -> list[tuple[Process, int]]:
        if self._holdActive:
            return self._simulated(self._advanceHold())
        if self._fixedActive:
            return self._simulated(self._fixedValue)
        if self._demoActive:
            return self._simulated(self._advanceDemo())
        return self._live()

    @staticmethod
    def _simulated(count: int) -> list[tuple[Process, int]]:
        return [(Process.simulated(), count)]

    def _advanceDemo(self) -> int:
        self._demoPct += DEMO_STEP * self._demoDirection
        if self._demoPct >= 1.0:
            self._demoPct = 1.0
            self._demoDirection = -1
        elif self._demoPct <= 0.0:
            self._demoPct = 0.0
            self._demoDirection = 1
        return int(self._gdiMax() * self._demoPct)

    def _advanceHold(self) -> int:
        step = HOLD_STEP if self._holdPressed else -HOLD_DECAY_STEP
        self._holdPct = max(0.0, min(1.0, self._holdPct + step))
        if not self._holdPressed and self._holdPct <= 0.0:
            self._holdActive = False
        return int(self._gdiMax() * self._holdPct)

    # ── Preview modes ─────────────────────────────────────────────────────────

    def demoActive(self) -> bool:
        return self._demoActive

    def setDemo(self, enabled: bool) -> None:
        self._demoActive = enabled
        self._demoPct = 0.0
        self._demoDirection = 1

    def holdRevActive(self) -> bool:
        return self._holdActive

    def startHoldRev(self) -> None:
        """Simulates holding the throttle down: it climbs while pressed and, once released,
        keeps going on its own until it decays back down to zero."""
        self._holdPressed = True
        if not self._holdActive:
            self._holdActive = True
            self._holdPct = 0.0

    def stopHoldRev(self) -> None:
        self._holdPressed = False

    def setFixed(self, active: bool, value: int) -> None:
        self._fixedActive = active
        self._fixedValue = value

    def fixed(self) -> tuple[bool, int]:
        return self._fixedActive, self._fixedValue

    def stopPreviews(self) -> None:
        """Back to the real processes. The fixed value is kept for the next time it is turned on."""
        self.setDemo(False)
        self._holdActive = False
        self._holdPressed = False
        self._fixedActive = False
