from src.core.process import Process


class ProcessLabels:
    """The free names the user gives to running processes. A name belongs to a PID while that process
    lives; the last name used for each executable is remembered to suggest it to the next instance."""

    def __init__(self, lastNames: dict[str, str] | None = None):
        self._namesByPid: dict[int, str] = {}
        self._lastNameByExecutable: dict[str, str] = dict(lastNames or {})

    def nameFor(self, process: Process) -> str | None:
        return self._namesByPid.get(process.pid)

    def displayNameFor(self, process: Process) -> str:
        return self.nameFor(process) or process.displayName()

    def rename(self, process: Process, name: str) -> None:
        name = name.strip()
        if not name:
            self._namesByPid.pop(process.pid, None)
            return
        self._namesByPid[process.pid] = name
        self._lastNameByExecutable[process.name] = name

    def suggestionFor(self, process: Process) -> str | None:
        if self.nameFor(process) is not None:
            return None
        return self._lastNameByExecutable.get(process.name)

    def acceptSuggestion(self, process: Process) -> None:
        suggestion = self.suggestionFor(process)
        if suggestion is not None:
            self.rename(process, suggestion)

    def keepOnly(self, alive: list[Process]) -> None:
        """Forgets the names of the processes that are gone: their PID may be reused by another process."""
        alivePids = {process.pid for process in alive}
        self._namesByPid = {pid: name for pid, name in self._namesByPid.items() if pid in alivePids}

    def toDict(self) -> dict[str, str]:
        return dict(self._lastNameByExecutable)

    @classmethod
    def fromDict(cls, saved) -> "ProcessLabels":
        if not isinstance(saved, dict):
            return cls()
        return cls({
            executable: name.strip() for executable, name in saved.items()
            if executable and isinstance(name, str) and name.strip()
        })
