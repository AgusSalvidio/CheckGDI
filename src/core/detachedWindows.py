from src.core.gaugeDesign import GaugeDesign
from src.core.process import Process
from src.core.windowContext import WindowContext


class DetachedWindows:
    """The processes taken out of the group into windows of their own, and what is remembered of them
    between runs. PIDs change between runs, so what is remembered is how many instances of each
    executable had a window: the same number of those running at startup (lowest PID first) get one."""

    def __init__(self, base, remembered, remember: bool):
        self._base = base
        self._windows: dict[int, WindowContext] = {}
        self._processes: dict[int, Process] = {}
        self._remembered = self._validCounts(remembered)
        self._remember = remember
        self._restored = False

    def detach(self, process: Process, design: GaugeDesign) -> bool:
        """Gives the process a window with a copy of the design, and says whether it got one. The made-up
        process of the previews stays in the group: it is gone as soon as the preview ends."""
        if process.isSimulated() or self.isDetached(process):
            return False
        self._open(process, design)
        self._rememberOpenWindows()
        return True

    def reattach(self, process: Process) -> bool:
        """Closes the window of the process, and says whether it had one."""
        if not self.isDetached(process):
            return False
        del self._windows[process.pid]
        del self._processes[process.pid]
        self._rememberOpenWindows()
        return True

    def isDetached(self, process: Process) -> bool:
        return process.pid in self._windows

    def windowContextFor(self, process: Process) -> WindowContext | None:
        return self._windows.get(process.pid)

    def keepOnly(self, running: list[Process], design: GaugeDesign) -> None:
        """Closes the windows of the processes that stopped running. The first time, it also opens the
        remembered windows, if it remembers them. What is remembered stays as it was."""
        alivePids = {process.pid for process in running}
        self._windows = {pid: window for pid, window in self._windows.items() if pid in alivePids}
        self._processes = {pid: process for pid, process in self._processes.items() if pid in alivePids}
        if not self._restored:
            self._restored = True
            if self._remember:
                self._restore(running, design)

    def remembered(self) -> dict[str, int]:
        return dict(self._remembered)

    def remembers(self) -> bool:
        return self._remember

    def setRemembers(self, remember: bool) -> None:
        self._remember = remember

    def _open(self, process: Process, design: GaugeDesign) -> None:
        self._windows[process.pid] = WindowContext(self._base, design)
        self._processes[process.pid] = process

    def _restore(self, running: list[Process], design: GaugeDesign) -> None:
        for executable, count in self._remembered.items():
            candidates = sorted((p for p in running if p.name == executable), key=lambda p: p.pid)
            for process in candidates[:count]:
                self._open(process, design)

    def _rememberOpenWindows(self) -> None:
        counts: dict[str, int] = {}
        for process in self._processes.values():
            counts[process.name] = counts.get(process.name, 0) + 1
        self._remembered = counts

    @staticmethod
    def _validCounts(saved) -> dict[str, int]:
        if not isinstance(saved, dict):
            return {}
        return {
            name: count for name, count in saved.items()
            if name and isinstance(name, str) and isinstance(count, int) and not isinstance(count, bool) and count > 0
        }
