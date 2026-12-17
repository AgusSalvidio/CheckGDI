import random

from src.core.process import Process

GDI_LIMIT = 10000  # What Windows allows a process by default
FIRST_PID = 4100
START_RANGE = (40, 120)
LEAKING_STEPS = (-4, 20)


class SimulatedProcessManager:
    """Stands in for ProcessManager where GDI doesn't exist, so the app can be developed and tried on any OS.
    Each configured name runs as one process that leaks: its GDI count climbs through the warn and
    critical zones until it reaches the limit, and then starts over."""

    def __init__(self, rng: random.Random | None = None):
        self._rng = rng or random.Random()
        self._pids: set[int] = set()
        self._counts: dict[int, int] = {}

    def processesNamed(self, names: list[str]) -> list[Process]:
        processes = []
        for index, name in enumerate(names):
            pid = FIRST_PID + 4 * index
            self._pids.add(pid)
            processes.append(Process.composedOf(
                name=f"{name}.exe", pid=pid, exe=f"{name}.exe", description=f"{name} (simulated)",
            ))
        return processes

    def gdiCountFor(self, process: Process) -> int | None:
        if process.pid not in self._pids:
            return None
        if process.pid not in self._counts:
            count = self._rng.randint(*START_RANGE)
        else:
            count = self._counts[process.pid] + self._rng.randint(*LEAKING_STEPS)
            if count >= GDI_LIMIT:
                count = self._rng.randint(*START_RANGE)
        self._counts[process.pid] = max(count, 0)
        return self._counts[process.pid]
