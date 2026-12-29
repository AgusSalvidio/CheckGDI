import tkinter as tk
from typing import Callable

from src.ui.palette import BG_DARK, COLOR_RED, FG_MUTED
from src.ui.settings.settingsTab import SettingsTab
from src.ui.widgets import addDropdown, flatButton, textField


class ProfilesTab(SettingsTab):
    label = "Profiles"

    def build(self, parent):
        context = self._context
        self._addTitle(parent, "Profiles")
        addDropdown(
            parent, context.activeProfile(), [(name, name) for name in context.profileNames()],
            lambda name: self._apply(context.setActiveProfile, name),
        )
        self._addNameForm(
            parent, "Rename current profile", "✎ Rename", context.activeProfile(),
            lambda name: context.renameProfile(context.activeProfile(), name),
        )
        self._addNameForm(parent, "New profile from the current one", "Create", "", context.createProfile)

        delete = flatButton(
            parent, "Delete current profile", lambda: self._apply(context.deleteProfile, context.activeProfile()), padx=8,
        )
        delete.pack(anchor="w", padx=14, pady=(12, 6))
        if len(context.profileNames()) <= 1:
            delete.configure(state="disabled")

    def _apply(self, change: Callable[[str], None], name: str) -> None:
        change(name)
        self._reopen()

    def _addNameForm(self, parent: tk.Frame, caption: str, action: str, initial: str,
                     change: Callable[[str], None]) -> None:
        """A field for a profile name and the button that uses it. A name that is taken is refused with a warning."""
        def smallLabel(text: str, color: str) -> tk.Label:
            return tk.Label(parent, text=text, bg=BG_DARK, fg=color, font=("Consolas", 8), anchor="w", padx=14)

        smallLabel(caption, FG_MUTED).pack(fill="x", pady=(10, 2))
        row = tk.Frame(parent, bg=BG_DARK)
        row.pack(fill="x", padx=14, pady=(0, 2))
        typed = tk.StringVar(value=initial)
        textField(row, typed).pack(side="left", fill="x", expand=True, padx=(0, 6))
        warning = smallLabel("A profile with that name already exists", COLOR_RED)

        def submit() -> None:
            name = typed.get().strip()
            if name in ("", initial):
                return
            if name in self._context.profileNames():
                warning.pack(fill="x", pady=(0, 4), after=row)
                return
            self._apply(change, name)

        flatButton(row, action, submit, padx=8).pack(side="left")
