"""A window of its own for one process taken out of the group. It draws that process with its own
design (a WindowContext) and gives it back to the group when closed."""

import tkinter as tk
from typing import Callable

from src.core.process import Process
from src.ui import cards
from src.ui import windowSizes
from src.ui.palette import BG_DARK
from src.ui.renameDialog import RenameDialog
from src.ui.settingsDialog import SettingsDialog
from src.ui.toolButtons import ToolButtons

DEFAULT_SIZE = "300x300"
BARS_SIZE = "320x110"


class ProcessWindow(tk.Toplevel):
    def __init__(self, owner: tk.Tk, windowContext, process: Process, onClose: Callable[[Process], None],
                 onChange: Callable[[], None]) -> None:
        super().__init__(owner, bg=BG_DARK)
        self._context = windowContext
        self._process = process
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", lambda: onClose(self._process))
        settings = SettingsDialog(self, windowContext, onChange=onChange)
        rename = RenameDialog(self, windowContext, lambda: [self._process], onChange)
        self._tools = ToolButtons(self, settings.open, rename.open, fontSize=9, padx=4, pady=1)
        self._body = tk.Frame(self, bg=BG_DARK)
        self._body.pack(fill="both", expand=True)
        self._sizedFor: str | None = None
        self._card = None
        self._count: int | None = None
        self._cardLayout: tuple | None = None

    def show(self, process: Process, count: int) -> None:
        """Shows the new count on the card it has, unless something else changed and the card has to be built again.
        With nothing new it draws nothing: a preview asks for the same count on every one of its many refreshes."""
        self._process = process
        self.title(self._context.displayNameFor(process))
        self._fitToView()
        layout = cards.layoutOf(self._context, [process])
        if layout == self._cardLayout:
            if count == self._count:
                return
            self._card.show(count)
        else:
            self._cardLayout, self._count = layout, None
            self._buildCard(process, count)
        self._count = count  # only once it is drawn: one that failed is tried again on the next refresh

    def _buildCard(self, process: Process, count: int) -> None:
        for widget in self._body.winfo_children():
            widget.destroy()
        if self._context.viewStyle() == "gauge":
            self._card = cards.GaugeCard(self._body, process, count, self._context, compact=True)
        else:
            self._card = cards.BarCard(self._body, process, count, self._context)

    def _placeTools(self, floating: bool) -> None:
        """Floating over the gauge, or in a strip of their own over the bar card, which has no room for them."""
        if floating:
            self._tools.pack_forget()
            self._tools.place(relx=1.0, rely=0.0, x=-2, y=2, anchor="ne")
            self._tools.lift()
        else:
            self._tools.place_forget()
            self._tools.pack(side="top", anchor="e", before=self._body)

    def _fitToView(self) -> None:
        """Sets the minimum size of the view in use, and an initial size when the view changes."""
        view = windowSizes.viewOf(self._context)
        if view == self._sizedFor:
            return
        self._sizedFor = view
        self._placeTools(floating=view != "bars")
        self.minsize(*windowSizes.minimumSizeOf(view))
        self.geometry({"bars": BARS_SIZE}.get(view, DEFAULT_SIZE))
