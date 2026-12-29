import tkinter as tk
from typing import Callable

from src.ui.palette import BG_DARK
from src.ui.settings.settingsTab import SettingsTab
from src.ui.widgets import addCheckRow, flatButton, slider

FIXED_SIM_RESOLUTION = 10


class TestingTab(SettingsTab):
    """Simulated values, to see a design without a real process."""

    label = "Testing"

    def __init__(self, context, onChange: Callable[[], None], reopen: Callable[[], None], previews) -> None:
        super().__init__(context, onChange, reopen)
        self._previews = previews

    def build(self, parent):
        previews = self._previews
        self._addTitle(parent, "Testing")
        addCheckRow(
            parent, "Simulate values (automatic sweep)", previews.demoActive, previews.setDemo, self._onChange, padx=14,
        )

        hold = flatButton(parent, "Hold to raise the GDI count", padx=8, pady=6)
        hold.pack(fill="x", padx=14, pady=(10, 6))
        hold.bind("<ButtonPress-1>", lambda e: self._pressHoldRev())
        hold.bind("<ButtonRelease-1>", lambda e: previews.stopHoldRev())

        addCheckRow(
            parent, "Lock to a fixed value", lambda: previews.fixed()[0],
            lambda active: previews.setFixed(active, previews.fixed()[1]), self._onChange, padx=14, pady=(12, 0),
        )
        row = tk.Frame(parent, bg=BG_DARK)
        row.pack(fill="x", padx=14)
        value = tk.IntVar(value=previews.fixed()[1])
        slider(
            row, value, lambda _: self._lockTo(value.get()), 0, self._context.gdiMax(), FIXED_SIM_RESOLUTION,
        ).pack(fill="x")

    def _lockTo(self, value: int) -> None:
        self._previews.setFixed(self._previews.fixed()[0], value)
        self._onChange()

    def _pressHoldRev(self) -> None:
        wasActive = self._previews.holdRevActive()
        self._previews.startHoldRev()
        if not wasActive:
            self._onChange()
