"""Small, reusable Tkinter widget builders shared by the settings dialog (and anywhere
else a themed button / dropdown / color picker / slider / text or number row is needed)."""

import re
import tkinter as tk
from tkinter import colorchooser
from typing import Callable, Iterable

from src.ui.palette import BG_DARK, BG_CARD, FG_HEADER

ROW_LABEL_WIDTH = 15

# Curated shortlist of fonts that read well at small dashboard sizes and ship with Windows,
# so the picker doesn't have to enumerate every font installed on the machine.
FONT_CHOICES = (
    ("auto", "Auto (style default)"),
    ("Consolas", "Consolas"),
    ("Bahnschrift", "Bahnschrift"),
    ("Segoe UI", "Segoe UI"),
    ("Segoe UI Semibold", "Segoe UI Semibold"),
    ("Trebuchet MS", "Trebuchet MS"),
    ("Georgia", "Georgia"),
    ("Courier New", "Courier New"),
    ("Arial Black", "Arial Black"),
    ("Impact", "Impact"),
)


# ── Themed widgets ───────────────────────────────────────────────────────────────

def flatButton(parent: tk.Widget, text: str, command: Callable[[], None] | str = "", **options) -> tk.Button:
    return tk.Button(
        parent, text=text, command=command, bg=BG_CARD, fg=FG_HEADER, activebackground=BG_CARD,
        activeforeground=FG_HEADER, font=("Consolas", 9), relief="flat", **options,
    )


def textField(parent: tk.Widget, variable: tk.StringVar) -> tk.Entry:
    return tk.Entry(
        parent, textvariable=variable, bg=BG_CARD, fg=FG_HEADER, insertbackground=FG_HEADER, relief="flat",
        font=("Consolas", 9),
    )


def slider(parent: tk.Widget, variable: tk.Variable, command: Callable, frm: float, to: float,
           resolution: float) -> tk.Scale:
    return tk.Scale(
        parent, from_=frm, to=to, resolution=resolution, orient="horizontal", variable=variable, command=command,
        bg=BG_DARK, fg=FG_HEADER, troughcolor=BG_CARD, highlightthickness=0, activebackground=BG_CARD,
        font=("Consolas", 8), showvalue=True,
    )


def _optionMenu(parent: tk.Widget, shown: str, options: list[tuple[str, str]],
                onPick: Callable[[str], None]) -> tk.OptionMenu:
    """A menu of (value, label) options that starts with the label `shown` and picks values."""
    valueByLabel = {label: value for value, label in options}
    menu = tk.OptionMenu(
        parent, tk.StringVar(value=shown), *valueByLabel, command=lambda label: onPick(valueByLabel[label]),
    )
    menu.configure(
        bg=BG_CARD, fg=FG_HEADER, activebackground=BG_CARD, activeforeground=FG_HEADER,
        font=("Consolas", 9), relief="flat", highlightthickness=0, anchor="w",
    )
    menu["menu"].configure(bg=BG_CARD, fg=FG_HEADER, font=("Consolas", 9))
    return menu


# ── Rows ─────────────────────────────────────────────────────────────────────────

def _titledRow(parent: tk.Widget, title: str) -> tk.Frame:
    """A row that starts with its title; whatever goes in it is packed to the left."""
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16, pady=3)
    tk.Label(
        row, text=title, bg=BG_DARK, fg=FG_HEADER, font=("Consolas", 9), anchor="w", width=ROW_LABEL_WIDTH,
    ).pack(side="left")
    return row


def addDropdown(parent: tk.Widget, value: str, options: Iterable[tuple[str, str]],
                onPick: Callable[[str], None]) -> None:
    """Picks one of N values from a compact dropdown that shows each value's label."""
    options = list(options)
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16)
    _optionMenu(row, dict(options).get(value, options[0][1]), options, onPick).pack(fill="x", pady=(0, 6))


def addFontPickerRow(parent: tk.Widget, title: str, getRaw: Callable[[], str],
                     setRaw: Callable[[str], None], onChange: Callable[[], None]) -> None:
    def onPick(font: str) -> None:
        setRaw(font)
        onChange()

    shown = dict(FONT_CHOICES).get(getRaw(), getRaw())
    _optionMenu(_titledRow(parent, title), shown, list(FONT_CHOICES), onPick).pack(side="left", fill="x", expand=True)


def addColorPickerRow(parent: tk.Widget, title: str, resolve: Callable[[], str],
                      setRaw: Callable[[str], None], onChange: Callable[[], None]) -> None:
    """`resolve` gives the color in use, which the swatch shows; "auto" is set to go back to the default."""
    row = _titledRow(parent, title)
    swatch = tk.Label(row, text="  ", bg=resolve(), relief="solid", borderwidth=1, width=3)
    swatch.pack(side="left", padx=(0, 6))

    def choose(color: str) -> None:
        setRaw(color)
        swatch.configure(bg=resolve())
        onChange()

    def pick() -> None:
        picked = colorchooser.askcolor(color=resolve(), parent=row.winfo_toplevel(), title=title)
        if picked and picked[1]:
            choose(picked[1])

    flatButton(row, "Pick", pick, padx=6).pack(side="left", padx=(0, 4))
    flatButton(row, "Auto", lambda: choose("auto"), padx=6).pack(side="left")


def typedInteger(text: str) -> int | None:
    """The whole number written so far in a field, or None while it is empty or half written (e.g. "-")."""
    text = text.strip()
    return int(text) if re.fullmatch(r"-?\d+", text) else None


def addNumberRow(parent: tk.Widget, title: str, getValue: Callable[[], int],
                  setValue: Callable[[int], None], onChange: Callable[[], None], lo: int, hi: int) -> None:
    """An integer field that applies each whole number as it is typed. `setValue` may refuse a value with a
    ValueError; the field keeps what was typed, and shows the current value on Enter or when it loses focus."""
    row = _titledRow(parent, title)
    var = tk.StringVar(value=str(getValue()))

    def apply(*_) -> None:
        value = typedInteger(var.get())
        if value is None:
            return
        try:
            setValue(value)
        except ValueError:
            return
        onChange()

    def showCurrent(_event=None) -> None:
        var.set(str(getValue()))

    # The arrows write the variable too, so this one trace applies both what is typed and what the arrows set.
    var.trace_add("write", apply)
    spinbox = tk.Spinbox(
        row, from_=lo, to=hi, textvariable=var, width=8, bg=BG_CARD, fg=FG_HEADER,
        insertbackground=FG_HEADER, buttonbackground=BG_CARD, relief="flat", font=("Consolas", 9),
    )
    spinbox.pack(side="left")
    spinbox.bind("<Return>", showCurrent)
    spinbox.bind("<FocusOut>", showCurrent)


def addTextRow(parent: tk.Widget, title: str, getValue: Callable[[], str],
               setValue: Callable[[str], None], onChange: Callable[[], None]) -> None:
    row = _titledRow(parent, title)
    var = tk.StringVar(value=getValue())

    def apply(*_) -> None:
        setValue(var.get())
        onChange()

    # Applied on every keystroke, so the change shows while it is typed.
    var.trace_add("write", apply)
    textField(row, var).pack(side="left", fill="x", expand=True)


def addCheckRow(parent: tk.Widget, title: str, getValue: Callable[[], bool], setValue: Callable[[bool], None],
                onChange: Callable[[], None], padx: int = 16, pady: int | tuple[int, int] = 0) -> None:
    var = tk.BooleanVar(value=getValue())

    def apply() -> None:
        setValue(var.get())
        onChange()

    tk.Checkbutton(
        parent, text=title, variable=var, command=apply, bg=BG_DARK, fg=FG_HEADER, selectcolor=BG_CARD,
        activebackground=BG_DARK, activeforeground=FG_HEADER, font=("Consolas", 9), anchor="w", padx=padx,
        highlightthickness=0,
    ).pack(fill="x", pady=pady)


def addSliderRow(parent: tk.Widget, title: str, getValue: Callable[[], float],
                 setValue: Callable[[float], None], onChange: Callable[[], None],
                 frm: float = 0.5, to: float = 2.5, resolution: float = 0.1) -> None:
    tk.Label(
        parent, text=title, bg=BG_DARK, fg=FG_HEADER,
        font=("Consolas", 9), anchor="w", padx=16,
    ).pack(fill="x", pady=(6, 0))

    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16)
    var = tk.DoubleVar(value=getValue())

    def apply(_value) -> None:
        setValue(var.get())
        onChange()

    slider(row, var, apply, frm, to, resolution).pack(fill="x")
