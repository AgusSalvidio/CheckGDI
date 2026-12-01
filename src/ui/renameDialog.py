"""Popup to give free names to the processes a window shows. A process that has none yet, but
whose executable was named before, is offered that last name."""

import tkinter as tk
from typing import Callable

from src.core.process import Process
from src.ui.palette import BG_DARK, BG_CARD, BAR_BG, FG_HEADER, FG_MUTED


class RenameDialog:
    def __init__(self, owner: tk.Misc, context, processes: Callable[[], list[Process]],
                 onChange: Callable[[], None]) -> None:
        self._owner = owner
        self._context = context
        self._processes = processes
        self._onChange = onChange
        self._window: tk.Toplevel | None = None
        self._entries: list[tuple[Process, tk.StringVar]] = []

    def open(self) -> None:
        if self._window is not None and self._window.winfo_exists():
            self._window.lift()
            return
        self._build()

    def _build(self) -> None:
        popup = tk.Toplevel(self._owner, bg=BG_DARK)
        self._window = popup
        popup.title("Nombres")
        popup.attributes("-topmost", True)
        popup.resizable(False, False)
        popup.transient(self._owner)
        self._entries = []

        tk.Label(
            popup, text="Nombre de cada proceso", bg=BG_DARK, fg=FG_HEADER,
            font=("Consolas", 10, "bold"), anchor="w", padx=14, pady=10,
        ).pack(fill="x")

        processes = self._processes()
        if not processes:
            tk.Label(popup, text="No hay procesos", bg=BG_DARK, fg=FG_MUTED, font=("Consolas", 9), padx=14).pack()
        for process in processes:
            self._buildRow(popup, process)

        footer = tk.Frame(popup, bg=BG_DARK)
        footer.pack(fill="x", pady=10)
        tk.Button(
            footer, text="Guardar", command=self._save, bg="#3a5c3a", fg=FG_HEADER, activebackground="#446b44",
            activeforeground=FG_HEADER, font=("Consolas", 9, "bold"), relief="flat", padx=14, pady=4,
        ).pack(side="right", padx=(6, 14))
        tk.Button(
            footer, text="Cancelar", command=popup.destroy, bg=BG_CARD, fg=FG_MUTED, activebackground=BG_CARD,
            activeforeground=FG_HEADER, font=("Consolas", 9), relief="flat", padx=14, pady=4,
        ).pack(side="right")

    def _buildRow(self, popup: tk.Toplevel, process: Process) -> None:
        tk.Label(
            popup, text=f"{process.displayName()}  ·  PID  {process.pid}", bg=BG_DARK, fg=FG_MUTED,
            font=("Consolas", 8), anchor="w", padx=14,
        ).pack(fill="x")
        row = tk.Frame(popup, bg=BG_DARK)
        row.pack(fill="x", padx=14, pady=(0, 8))

        var = tk.StringVar(value=self._context.nameOf(process) or "")
        tk.Entry(
            row, textvariable=var, width=28, bg=BG_CARD, fg=FG_HEADER, insertbackground=FG_HEADER,
            relief="flat", font=("Consolas", 9),
        ).pack(side="left", fill="x", expand=True)
        self._entries.append((process, var))

        suggestion = self._context.suggestedNameFor(process)
        if suggestion is not None:
            tk.Button(
                row, text=f"Usar «{suggestion}»", command=lambda v=var, s=suggestion: v.set(s),
                bg=BAR_BG, fg=FG_HEADER, activebackground=BG_CARD, activeforeground=FG_HEADER,
                font=("Consolas", 8), relief="flat", padx=6,
            ).pack(side="left", padx=(6, 0))

    def _save(self) -> None:
        for process, var in self._entries:
            if var.get().strip() != (self._context.nameOf(process) or ""):
                self._context.renameProcess(process, var.get())
        self._window.destroy()
        self._onChange()
