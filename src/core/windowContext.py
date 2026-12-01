from src.core.designAccess import DesignAccess
from src.core.gaugeDesign import GaugeDesign


class WindowContext(DesignAccess):
    """What a detached process window knows: its own design (a copy of the one it was detached with)
    and, for everything else, the application context it belongs to."""

    def __init__(self, base, design: GaugeDesign):
        self._base = base
        self._design = design
        self._sessionSnapshot: GaugeDesign | None = None

    def __getattr__(self, name):
        # Only reached for what this class does not define: the settings shared by every window.
        return getattr(self._base, name)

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
