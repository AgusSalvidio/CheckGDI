"""The two small buttons every window carries in its corner: settings (⚙) and rename (✎)."""

import tkinter as tk
from typing import Callable

from src.ui.palette import BG_DARK, BG_CARD, FG_HEADER, FG_MUTED


class ToolButtons(tk.Frame):
    def __init__(self, parent: tk.Misc, onSettings: Callable[[], None], onRename: Callable[[], None],
                 fontSize: int = 11, padx: int = 10, pady: int = 0) -> None:
        super().__init__(parent, bg=BG_DARK)
        for text, command in (("✎", onRename), ("⚙", onSettings)):
            tk.Button(
                self, text=text, command=command,
                bg=BG_DARK, fg=FG_MUTED, activebackground=BG_CARD, activeforeground=FG_HEADER,
                font=("Consolas", fontSize), relief="flat", bd=0, padx=padx, pady=pady, cursor="hand2",
            ).pack(side="left")
