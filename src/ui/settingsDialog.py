"""The Settings window: a compact left-nav / right-content layout. It owns the window, the navigation and
Save / Cancel; what each tab shows is in src/ui/settings."""

import tkinter as tk
from typing import Callable

from src.ui.palette import BG_DARK, BG_CARD, BAR_BG, FG_HEADER, FG_MUTED
from src.ui.settings.designTabs import BarsTab, CardsTab, DesignTab, NeedleTab, ScaleTab, ZonesTab
from src.ui.settings.profilesTab import ProfilesTab
from src.ui.settings.settingsTab import SettingsTab
from src.ui.settings.testingTab import TestingTab
from src.ui.settings.viewTab import ViewTab

NAV_WIDTH = 128
CONTENT_WIDTH = 330
POPUP_HEIGHT = 420
SIDE_GAP = 14


class SettingsDialog:
    def __init__(self, owner: tk.Tk, context, onChange: Callable[[], None], previews=None) -> None:
        """`previews` (the ResultSources of the main window) enables the "Testing" tab and the
        application-wide ones (View, Profiles); without it the dialog only edits a window's own design."""
        self._owner = owner
        self._context = context
        self._onChange = onChange
        self._previews = previews
        self._window: tk.Toplevel | None = None
        self._navButtons: dict[SettingsTab, tk.Button] = {}
        self._tabFrames: dict[SettingsTab, tk.Frame] = {}
        self._tabs = self._allTabs()
        self._activeTab = self._tabs[0]

    def _allTabs(self) -> list[SettingsTab]:
        tabs = [
            tab(self._context, self._onChange, self.reopen)
            for tab in (DesignTab, NeedleTab, ZonesTab, ScaleTab, BarsTab, CardsTab)
        ]
        if self._previews is None:
            return tabs
        return [
            ViewTab(self._context, self._changeView, self.reopen),
            ProfilesTab(self._context, self._onChange, self.reopen),
            *tabs,
            TestingTab(self._context, self._onChange, self.reopen, self._previews),
        ]

    def isOpen(self) -> bool:
        return self._window is not None and self._window.winfo_exists()

    def open(self) -> None:
        """Opens it beside the main window; if it is already open, only brings it to the front, where it is."""
        if self.isOpen():
            self._window.lift()
            return
        self._context.beginEditSession()
        self._openWindow()

    def reopen(self) -> None:
        """Builds the controls again after a change that alters which ones are shown or their values (e.g. a
        profile switch). It does so in the same window, so the window stays where the user put it. Keeps
        whichever tab was open and does NOT touch the edit session (still uncommitted until Save/Cancel)."""
        self._onChange()
        if not self.isOpen():
            self._openWindow()
            return
        for child in self._window.winfo_children():
            child.destroy()
        self._build()

    def _openWindow(self) -> None:
        popup = tk.Toplevel(self._owner, bg=BG_DARK)
        self._window = popup
        popup.title("Settings")
        popup.attributes("-topmost", True)
        popup.resizable(False, False)
        popup.transient(self._owner)
        popup.protocol("WM_DELETE_WINDOW", self._cancel)
        self._build()
        self._positionBesideOwner(popup)

    def _commit(self) -> None:
        self._context.commitEditSession()
        self._stopPreviews()
        self._onChange()
        self._closeWindow()

    def _cancel(self) -> None:
        self._context.cancelEditSession()
        self._stopPreviews()
        self._onChange()
        self._closeWindow()

    def _stopPreviews(self) -> None:
        # A preview left on would keep showing made-up numbers, with no notifications, after the dialog closes.
        if self._previews is not None:
            self._previews.stopPreviews()

    def _closeWindow(self) -> None:
        if self.isOpen():
            self._window.destroy()
        self._window = None

    # ── Placement ─────────────────────────────────────────────────────────────

    def _positionBesideOwner(self, popup: tk.Toplevel) -> None:
        """Places the popup, when it opens, to the right of the main window (or to the left if there
        isn't enough room on the right). From then on it stays wherever the user moves it."""
        popup.update_idletasks()
        ownerX, ownerY = self._owner.winfo_x(), self._owner.winfo_y()
        ownerW = self._owner.winfo_width()
        popupW = popup.winfo_reqwidth()
        screenW = popup.winfo_screenwidth()

        x = ownerX + ownerW + SIDE_GAP
        if x + popupW > screenW:
            x = max(ownerX - popupW - SIDE_GAP, 0)
        y = ownerY
        popup.geometry(f"+{x}+{y}")

    # ── Construction ──────────────────────────────────────────────────────────

    def _buildFooter(self, popup: tk.Toplevel) -> None:
        tk.Frame(popup, bg=BAR_BG, height=1).pack(side="bottom", fill="x")
        footer = tk.Frame(popup, bg=BG_DARK)
        footer.pack(side="bottom", fill="x")

        tk.Button(
            footer, text="Save", command=self._commit, bg="#3a5c3a", fg=FG_HEADER,
            activebackground="#446b44", activeforeground=FG_HEADER, font=("Consolas", 9, "bold"),
            relief="flat", padx=14, pady=4, cursor="hand2",
        ).pack(side="right", padx=(6, 14), pady=8)
        tk.Button(
            footer, text="Cancel", command=self._cancel, bg=BG_CARD, fg=FG_MUTED,
            activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
            relief="flat", padx=14, pady=4, cursor="hand2",
        ).pack(side="right", pady=8)

    def _build(self) -> None:
        """Fills the window with the controls."""
        popup = self._window
        tk.Label(
            popup, text="Settings", bg=BG_DARK, fg=FG_HEADER,
            font=("Consolas", 12, "bold"), anchor="w", padx=14, pady=10,
        ).pack(fill="x")
        tk.Frame(popup, bg=BAR_BG, height=1).pack(fill="x")

        self._buildFooter(popup)

        body = tk.Frame(popup, bg=BG_DARK)
        body.pack(fill="both", expand=True)

        nav = tk.Frame(body, bg=BG_CARD, width=NAV_WIDTH)
        nav.pack(side="left", fill="y")
        nav.pack_propagate(False)

        content = tk.Frame(body, bg=BG_DARK, width=CONTENT_WIDTH, height=POPUP_HEIGHT)
        content.pack(side="left", fill="both", expand=True)
        content.pack_propagate(False)

        self._tabFrames = {tab: tk.Frame(content, bg=BG_DARK) for tab in self._tabs}
        for tab, frame in self._tabFrames.items():
            tab.build(frame)
        self._navButtons = {tab: self._navButton(nav, tab) for tab in self._tabs}
        self._updateNavigation()

    def _navButton(self, nav: tk.Frame, tab: SettingsTab) -> tk.Button:
        button = tk.Button(
            nav, text=tab.label, command=lambda: self._showTab(tab),
            bg=BG_CARD, fg=FG_MUTED, activebackground=BAR_BG, activeforeground=FG_HEADER,
            disabledforeground="#4a4d5e", font=("Consolas", 9), relief="flat", bd=0,
            anchor="w", padx=14, pady=8, cursor="hand2",
        )
        button.pack(fill="x")
        return button

    # ── Navigation ────────────────────────────────────────────────────────────

    def _isEnabled(self, tab: SettingsTab) -> bool:
        return not tab.gaugeOnly or self._context.viewStyle() == "gauge"

    def _changeView(self) -> None:
        self._updateNavigation()
        self._onChange()

    def _updateNavigation(self) -> None:
        """Enables the tabs that make sense in the current view, and leaves the open one if it no longer does."""
        for tab, button in self._navButtons.items():
            button.configure(state="normal" if self._isEnabled(tab) else "disabled")
        if not self._isEnabled(self._activeTab):
            self._activeTab = next(tab for tab in self._tabs if self._isEnabled(tab))
        self._showTab(self._activeTab)

    def _showTab(self, shown: SettingsTab) -> None:
        self._activeTab = shown
        for frame in self._tabFrames.values():
            frame.pack_forget()
        self._tabFrames[shown].pack(fill="both", expand=True, padx=(4, 10), pady=10)
        for tab, button in self._navButtons.items():
            button.configure(bg=(BAR_BG if tab is shown else BG_CARD), fg=(FG_HEADER if tab is shown else FG_MUTED))
