class Process:
    def __init__(self, name: str, pid: int, exe: str | None = None, description: str | None = None):
        self.name = name
        self.pid = pid
        self.exe = exe
        self.description = description

    @classmethod
    def composedOf(cls, name: str, pid: int, exe: str | None = None, description: str | None = None):
        return cls(name=name, pid=pid, exe=exe, description=description)

    @classmethod
    def simulated(cls):
        """The stand-in process shown by the preview modes, which read no real process."""
        return cls.composedOf(name="demo.exe", pid=0, exe="demo.exe", description="Vista previa (simulado)")

    def displayName(self) -> str:
        return self.description or self.name
