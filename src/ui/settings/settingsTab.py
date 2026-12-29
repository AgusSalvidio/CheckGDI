import tkinter as tk
from typing import Callable

from src.ui import gaugeColors
from src.ui.palette import BG_DARK, FG_HEADER
from src.ui.widgets import addColorPickerRow, addFontPickerRow


class SettingsTab:
    """A tab of the Settings window: its name and the controls it shows. To add one, write a subclass with its
    `build` and list it in the dialog."""

    label = ""
    gaugeOnly = False  # it makes no sense while the view is set to bars

    def __init__(self, context, onChange: Callable[[], None], reopen: Callable[[], None]) -> None:
        """`onChange` shows a change in the windows; `reopen` also builds the controls again, for a change that
        alters the values of others."""
        self._context = context
        self._onChange = onChange
        self._reopen = reopen

    def build(self, parent: tk.Frame) -> None:
        raise NotImplementedError

    def _addTitle(self, parent: tk.Frame, title: str) -> None:
        tk.Label(
            parent, text=title, bg=BG_DARK, fg=FG_HEADER,
            font=("Consolas", 10, "bold"), anchor="w", padx=14,
        ).pack(fill="x", pady=(2, 8))

    # ── Rows that edit a value of the design ──────────────────────────────────

    def _designValue(self, field: str):
        return getattr(self._context.design(), field)

    def _setDesignValue(self, field: str, value) -> None:
        self._context.setDesign(self._context.design().replacing(**{field: value}))

    def _addColorRows(self, parent: tk.Frame, *titlesAndFields: tuple[str, str]) -> None:
        for title, field in titlesAndFields:
            addColorPickerRow(
                parent, title, lambda f=field: gaugeColors.resolvedColor(self._context, f),
                lambda color, f=field: self._setDesignValue(f, color), self._onChange,
            )

    def _addFontRow(self, parent: tk.Frame, title: str, field: str) -> None:
        addFontPickerRow(
            parent, title, lambda: self._designValue(field), lambda font: self._setDesignValue(field, font),
            self._onChange,
        )
