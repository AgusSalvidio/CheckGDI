"""A window of its own for one process taken out of the group. It draws that process with its own
design (a WindowContext) and gives it back to the group when closed."""

import tkinter as tk
from typing import Callable

from src.core.process import Process
from src.ui import cards
from src.ui import gaugeWidget
from src.ui.palette import BG_DARK

BARS_MINSIZE = (280, 90)
GAUGE_MINSIZE = (140, 140)
RECT_GAUGE_MINSIZE = (280, 120)
DEFAULT_SIZE = "300x300"
BARS_SIZE = "320x110"


class ProcessWindow(tk.Toplevel):
    def __init__(self, owner: tk.Tk, windowContext, process: Process, onClose: Callable[[Process], None]) -> None:
        super().__init__(owner, bg=BG_DARK)
        self._context = windowContext
        self._process = process
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", lambda: onClose(self._process))
        self._body = tk.Frame(self, bg=BG_DARK)
        self._body.pack(fill="both", expand=True)
        self._sizedFor: str | None = None

    def show(self, process: Process, count: int) -> None:
        self._process = process
        for widget in self._body.winfo_children():
            widget.destroy()
        self.title(self._context.displayNameFor(process))
        self._fitToView()
        if self._context.viewStyle() == "gauge":
            cards.renderGaugeCard(self._body, process, count, self._context, compact=True)
        else:
            cards.renderBarCard(self._body, process, count, self._context)

    def _fitToView(self) -> None:
        """Sets the minimum size of the view in use, and an initial size when the view changes."""
        view = "bars" if self._context.viewStyle() != "gauge" else (
            "rect" if gaugeWidget.isRectangularStyle(self._context.gaugeStyle()) else "round"
        )
        if view == self._sizedFor:
            return
        self._sizedFor = view
        self.minsize(*{"bars": BARS_MINSIZE, "rect": RECT_GAUGE_MINSIZE, "round": GAUGE_MINSIZE}[view])
        self.geometry({"bars": BARS_SIZE}.get(view, DEFAULT_SIZE))
