"""Small, reusable Tkinter widget builders shared by the settings dialog (and anywhere
else a themed collapsible section / radio group / color picker / slider is needed)."""

import re
import tkinter as tk
from tkinter import colorchooser
from typing import Callable, Iterable

from src.ui.palette import BG_DARK, BG_CARD, FG_HEADER, FG_MUTED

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


def addCollapsible(parent: tk.Widget, title: str, expanded: bool = False) -> tk.Frame:
    header = tk.Frame(parent, bg=BG_DARK)
    header.pack(fill="x", pady=(10, 0))

    content = tk.Frame(parent, bg=BG_DARK)

    def toggle() -> None:
        if content.winfo_ismapped():
            content.pack_forget()
            toggleBtn.configure(text="▸")
        else:
            content.pack(fill="x", after=header)
            toggleBtn.configure(text="▾")

    toggleBtn = tk.Button(
        header, text=("▾" if expanded else "▸"), command=toggle,
        bg=BG_DARK, fg=FG_MUTED, activebackground=BG_DARK, activeforeground=FG_HEADER,
        font=("Consolas", 9), relief="flat", bd=0, width=2, cursor="hand2",
    )
    toggleBtn.pack(side="left")

    tk.Label(
        header, text=title, bg=BG_DARK, fg=FG_HEADER,
        font=("Consolas", 9, "bold"), anchor="w",
    ).pack(side="left", fill="x", expand=True)

    if expanded:
        content.pack(fill="x", after=header)

    return content


def addRadioGroup(parent: tk.Widget, variable: tk.Variable, options: Iterable[tuple[str, str]],
                   command: Callable[[], None]) -> None:
    for value, label in options:
        tk.Radiobutton(
            parent, text=label, value=value, variable=variable, command=command,
            bg=BG_DARK, fg=FG_HEADER, selectcolor=BG_CARD, activebackground=BG_DARK,
            activeforeground=FG_HEADER, font=("Consolas", 9), anchor="w", padx=16,
            highlightthickness=0,
        ).pack(fill="x")


def addDropdown(parent: tk.Widget, variable: tk.Variable, options: Iterable[tuple[str, str]],
                 command: Callable[[], None]) -> None:
    """Same purpose as addRadioGroup (pick one of N values) but as a compact dropdown
    instead of a stacked list of bullets — better for longer option lists."""
    optionsList = list(options)
    labelByValue = dict(optionsList)
    valueByLabel = {label: value for value, label in optionsList}
    selectedLabel = tk.StringVar(value=labelByValue.get(variable.get(), optionsList[0][1]))

    def onPick(pickedLabel: str) -> None:
        variable.set(valueByLabel[pickedLabel])
        command()

    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16)
    menu = tk.OptionMenu(row, selectedLabel, *[label for _, label in optionsList], command=onPick)
    menu.configure(
        bg=BG_CARD, fg=FG_HEADER, activebackground=BG_CARD, activeforeground=FG_HEADER,
        font=("Consolas", 9), relief="flat", highlightthickness=0, anchor="w",
    )
    menu["menu"].configure(bg=BG_CARD, fg=FG_HEADER, font=("Consolas", 9))
    menu.pack(fill="x", pady=(0, 6))


def addColorPickerRow(parent: tk.Widget, title: str, resolve: Callable[[], str],
                       getRaw: Callable[[], str], setRaw: Callable[[str], None],
                       onChange: Callable[[], None], dialogOwner: tk.Misc) -> None:
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16, pady=3)

    tk.Label(
        row, text=title, bg=BG_DARK, fg=FG_HEADER, font=("Consolas", 9), anchor="w", width=ROW_LABEL_WIDTH,
    ).pack(side="left")

    swatch = tk.Label(row, text="  ", bg=resolve(), relief="solid", borderwidth=1, width=3)
    swatch.pack(side="left", padx=(0, 6))

    def pick() -> None:
        picked = colorchooser.askcolor(color=resolve(), parent=dialogOwner, title=title)
        if picked and picked[1]:
            setRaw(picked[1])
            swatch.configure(bg=resolve())
            onChange()

    def reset() -> None:
        setRaw("auto")
        swatch.configure(bg=resolve())
        onChange()

    tk.Button(
        row, text="Pick", command=pick, bg=BG_CARD, fg=FG_HEADER,
        activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
        relief="flat", padx=6,
    ).pack(side="left", padx=(0, 4))
    tk.Button(
        row, text="Auto", command=reset, bg=BG_CARD, fg=FG_HEADER,
        activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
        relief="flat", padx=6,
    ).pack(side="left")


def typedInteger(text: str) -> int | None:
    """The whole number written so far in a field, or None while it is empty or half written (e.g. "-")."""
    text = text.strip()
    return int(text) if re.fullmatch(r"-?\d+", text) else None


def addNumberRow(parent: tk.Widget, title: str, getValue: Callable[[], int],
                  setValue: Callable[[int], None], onChange: Callable[[], None], lo: int, hi: int) -> None:
    """An integer field that applies each whole number as it is typed. `setValue` may refuse a value with a
    ValueError; the field keeps what was typed, and shows the current value on Enter or when it loses focus."""
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16, pady=3)
    tk.Label(
        row, text=title, bg=BG_DARK, fg=FG_HEADER, font=("Consolas", 9), anchor="w", width=ROW_LABEL_WIDTH,
    ).pack(side="left")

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
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16, pady=3)
    tk.Label(
        row, text=title, bg=BG_DARK, fg=FG_HEADER, font=("Consolas", 9), anchor="w", width=ROW_LABEL_WIDTH,
    ).pack(side="left")

    var = tk.StringVar(value=getValue())

    def apply(*_) -> None:
        setValue(var.get())
        onChange()

    # Applied on every keystroke, so the change shows while it is typed.
    var.trace_add("write", apply)
    tk.Entry(
        row, textvariable=var, bg=BG_CARD, fg=FG_HEADER, insertbackground=FG_HEADER,
        relief="flat", font=("Consolas", 9),
    ).pack(side="left", fill="x", expand=True)


def addCheckRow(parent: tk.Widget, title: str, getValue: Callable[[], bool],
                 setValue: Callable[[bool], None], onChange: Callable[[], None]) -> None:
    var = tk.BooleanVar(value=getValue())

    def apply() -> None:
        setValue(var.get())
        onChange()

    tk.Checkbutton(
        parent, text=title, variable=var, command=apply, bg=BG_DARK, fg=FG_HEADER, selectcolor=BG_CARD,
        activebackground=BG_DARK, activeforeground=FG_HEADER, font=("Consolas", 9), anchor="w", padx=16,
        highlightthickness=0,
    ).pack(fill="x")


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

    def onSliderChange(_value) -> None:
        setValue(var.get())
        onChange()

    tk.Scale(
        row, from_=frm, to=to, resolution=resolution, orient="horizontal", variable=var,
        command=onSliderChange, bg=BG_DARK, fg=FG_HEADER, troughcolor=BG_CARD,
        highlightthickness=0, activebackground=BG_CARD, font=("Consolas", 8), showvalue=True,
    ).pack(fill="x")


def addFontPickerRow(parent: tk.Widget, title: str, getRaw: Callable[[], str],
                      setRaw: Callable[[str], None], onChange: Callable[[], None]) -> None:
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16, pady=3)
    tk.Label(
        row, text=title, bg=BG_DARK, fg=FG_HEADER, font=("Consolas", 9), anchor="w", width=ROW_LABEL_WIDTH,
    ).pack(side="left")

    labelByValue = dict(FONT_CHOICES)
    valueByLabel = {label: value for value, label in FONT_CHOICES}
    selectedLabel = tk.StringVar(value=labelByValue.get(getRaw(), getRaw()))

    def onPick(pickedLabel: str) -> None:
        setRaw(valueByLabel[pickedLabel])
        onChange()

    menu = tk.OptionMenu(row, selectedLabel, *[label for _, label in FONT_CHOICES], command=onPick)
    menu.configure(
        bg=BG_CARD, fg=FG_HEADER, activebackground=BG_CARD, activeforeground=FG_HEADER,
        font=("Consolas", 9), relief="flat", highlightthickness=0, anchor="w",
    )
    menu["menu"].configure(bg=BG_CARD, fg=FG_HEADER, font=("Consolas", 9))
    menu.pack(side="left", fill="x", expand=True)
