from src.core.designAccess import DesignAccess
from src.core.gaugeDesign import GaugeDesign
from src.core.process import Process
from src.core.zones import Zones


class WindowContext(DesignAccess):
    """What a detached process window knows: its own design (a copy of the one it was detached with), and
    the few settings it shares with the application context it belongs to. Profiles, changing the view
    style and detaching belong to the main window only."""

    def __init__(self, base, design: GaugeDesign):
        self._base = base
        self._design = design
        self._sessionSnapshot: GaugeDesign | None = None

    # ── Shared with the application: the scale, the view, the cards and the process names ──

    def gdiMax(self) -> int:
        return self._base.gdiMax()

    def viewStyle(self) -> str:
        return self._base.viewStyle()

    def showBar(self) -> bool:
        return self._base.showBar()

    def showPercentage(self) -> bool:
        return self._base.showPercentage()

    def defaultZones(self) -> Zones:
        return self._base.defaultZones()

    def displayNameFor(self, process: Process) -> str:
        return self._base.displayNameFor(process)

    def nameOf(self, process: Process) -> str | None:
        return self._base.nameOf(process)

    def suggestedNameFor(self, process: Process) -> str | None:
        return self._base.suggestedNameFor(process)

    def renameProcess(self, process: Process, name: str) -> None:
        self._base.renameProcess(process, name)

    def design(self) -> GaugeDesign:
        return self._design

    def setDesign(self, design: GaugeDesign) -> None:
        self._design = design

    # ── Edit session (save/cancel workflow of the settings dialog) ─────────────

    def beginEditSession(self) -> None:
        self._sessionSnapshot = self._design

    def commitEditSession(self) -> None:
        self._sessionSnapshot = None

    def cancelEditSession(self) -> None:
        if self._sessionSnapshot is not None:
            self._design = self._sessionSnapshot
            self._sessionSnapshot = None
