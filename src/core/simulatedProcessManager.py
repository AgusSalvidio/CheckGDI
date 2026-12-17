import random

from src.core.process import Process

GDI_LIMIT = 10000  # What Windows allows a process by default
FIRST_PID = 4100
START_RANGE = (40, 120)
STEADY_STEPS = (-5, 5)
LEAKING_STEPS = (-4, 20)
INSTANCE_STEPS = (STEADY_STEPS, LEAKING_STEPS)


class SimulatedProcessManager:
    """Stands in for ProcessManager where GDI doesn't exist, so the app can be developed and tried on any OS.
    Each configured name runs as two instances: one whose GDI count stays steady, and one that leaks,
    climbing through the warn and critical zones until it reaches the limit and starts over."""

    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self._steps: dict[int, tuple[int, int]] = {}
        self._counts: dict[int, int] = {}

    def processesNamed(self, names: list[str]) -> list[Process]:
        processes = []
        for nameIndex, name in enumerate(names):
            for instance, steps in enumerate(INSTANCE_STEPS):
                pid = FIRST_PID + 4 * (nameIndex * len(INSTANCE_STEPS) + instance)
                self._steps[pid] = steps
                processes.append(Process.composedOf(
                    name=f"{name}.exe", pid=pid, exe=f"{name}.exe", description=f"{name} (simulated)",
                ))
        return processes

    def gdiCountFor(self, process: Process) -> int | None:
        steps = self._steps.get(process.pid)
        if steps is None:
            return None
        if process.pid not in self._counts:
            count = self._rng.randint(*START_RANGE)
        else:
            count = self._counts[process.pid] + self._rng.randint(*steps)
            if count >= GDI_LIMIT:
                count = self._rng.randint(*START_RANGE)
        self._counts[process.pid] = max(count, 0)
        return self._counts[process.pid]
