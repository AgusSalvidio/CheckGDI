"""Owns the "Visual settings" popup window: a compact left-nav / right-content layout
with tabs (View, Profiles, Design, Needle, Zones, Scale & text, Bars & LEDs, Cards,
Testing). Kept separate from MonitorWindow so the main window class only has to deal with
orchestration, not the whole settings-UI tree."""

import tkinter as tk
from typing import Callable

from src.core.gaugeDesign import clampedMajorSteps, MAJOR_STEPS_MAX
from src.ui.palette import BG_DARK, BG_CARD, BAR_BG, FG_HEADER, FG_MUTED, COLOR_RED
from src.ui.widgets import (
    addDropdown, addColorPickerRow, addSliderRow, addFontPickerRow, addNumberRow, addTextRow, addCheckRow,
)
from src.ui import gaugeColors, gaugeStyles

FIXED_SIM_RESOLUTION = 10

NAV_WIDTH = 128
CONTENT_WIDTH = 330
POPUP_HEIGHT = 420
SIDE_GAP = 14

# Tabs that only make sense for the gauge view; profiles and cards also style the bar cards.
GAUGE_TABS = ("design", "needle", "zones", "scale", "bars")


class SettingsDialog:
    def __init__(self, owner: tk.Tk, context, onChange: Callable[[], None], previews=None) -> None:
        """`previews` (the ResultSources of the main window) enables the "Testing" tab and the
        application-wide ones (View, Profiles); without it the dialog only edits a window's own design."""
        self._owner = owner
        self._context = context
        self._onChange = onChange
        self._previews = previews
        self._window: tk.Toplevel | None = None
        self._navButtons: dict[str, tk.Button] = {}
        self._tabFrames: dict[str, tk.Frame] = {}
        self._appScope = previews is not None
        self._homeTab = "view" if self._appScope else "cards"
        self._activeTab = "view" if self._appScope else "design"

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
        context = self._context
        popup = self._window
        self._navButtons = {}
        self._tabFrames = {}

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

        viewVar = tk.StringVar(value=context.viewStyle())
        gaugeVar = tk.StringVar(value=context.gaugeStyle())
        needleVar = tk.StringVar(value=context.needleStyle())
        zoneVar = tk.StringVar(value=context.zoneMode())

        def gaugeTabsEnabled() -> bool:
            return viewVar.get() == "gauge"

        def updateGaugeTabsState() -> None:
            state = "normal" if gaugeTabsEnabled() else "disabled"
            for key in GAUGE_TABS:
                if key in self._navButtons:
                    self._navButtons[key].configure(state=state)
            if not gaugeTabsEnabled() and self._activeTab in GAUGE_TABS:
                self._showTab(self._homeTab)

        def applyView() -> None:
            context.setViewStyle(viewVar.get())
            updateGaugeTabsState()
            self._onChange()

        def applyGauge() -> None:
            context.setGaugeStyle(gaugeVar.get())
            # The "auto" swatches show the style's own colors, so they have to be redrawn.
            self.reopen()

        def applyNeedle() -> None:
            context.setNeedleStyle(needleVar.get())
            self._onChange()

        def applyZoneMode() -> None:
            context.setZoneMode(zoneVar.get())
            self._onChange()

        if self._appScope:
            viewFrame = tk.Frame(content, bg=BG_DARK)
            self._sectionTitle(viewFrame, "View")
            addDropdown(viewFrame, viewVar, (("bars", "Bars"), ("gauge", "Gauge (RPM)")), applyView)
            addCheckRow(
                viewFrame, "Remember separate windows on start", self._context.rememberDetached,
                self._context.setRememberDetached, lambda: None,
            )

            profilesFrame = tk.Frame(content, bg=BG_DARK)
            self._buildProfilesTab(profilesFrame)

        designFrame = tk.Frame(content, bg=BG_DARK)
        self._sectionTitle(designFrame, "Tachometer design")
        addDropdown(designFrame, gaugeVar, gaugeStyles.choices(), applyGauge)
        self._colorRow(designFrame, "Dial", "dialColor")
        self._colorRow(designFrame, "Numbers", "numberColor")
        self._fontRow(designFrame, "Font", "fontFamily")
        self._colorRow(designFrame, "Ticks", "tickColor")
        self._colorRow(designFrame, "Major ticks", "majorTickColor")
        self._colorRow(designFrame, "Bezel light", "bezelLightColor")
        self._colorRow(designFrame, "Bezel dark", "bezelDarkColor")
        self._colorRow(designFrame, "Inner ring", "innerRingColor")
        self._colorRow(designFrame, "Glow", "glowColor")

        needleFrame = tk.Frame(content, bg=BG_DARK)
        self._sectionTitle(needleFrame, "Needle")
        addDropdown(
            needleFrame, needleVar,
            (("auto", "Auto (style default)"), ("classic", "Classic"), ("sport", "Sport"), ("twin", "Twin rail"),
             ("line", "Line"), ("slim", "Slim (moto)")),
            applyNeedle,
        )
        self._colorRow(needleFrame, "Color", "needleColor")
        self._colorRow(needleFrame, "Tail", "needleTailColor")
        self._colorRow(needleFrame, "Hub ring", "hubRingColor")
        self._colorRow(needleFrame, "Hub cap", "hubCapColor")
        addSliderRow(needleFrame, "Thickness", context.needleThickness, context.setNeedleThickness, self._onChange)

        zonesFrame = tk.Frame(content, bg=BG_DARK)
        self._sectionTitle(zonesFrame, "Color zones")
        addDropdown(zonesFrame, zoneVar, (("multicolor", "Multicolor"), ("mono", "Mono")), applyZoneMode)
        self._buildZoneRows(zonesFrame)

        scaleFrame = tk.Frame(content, bg=BG_DARK)
        self._buildScaleTab(scaleFrame)

        barsFrame = tk.Frame(content, bg=BG_DARK)
        self._sectionTitle(barsFrame, "Bars, LEDs and ring")
        for title, field in (
            ("Lit segment", "litColor"), ("Unlit / track", "unlitColor"), ("LED on", "ledOnColor"),
            ("LED off", "ledOffColor"), ("Gradient low", "gradientLowColor"),
            ("Gradient mid", "gradientMidColor"), ("Gradient high", "gradientHighColor"),
        ):
            self._colorRow(barsFrame, title, field)

        cardsFrame = tk.Frame(content, bg=BG_DARK)
        self._sectionTitle(cardsFrame, "Cards and bars")
        for title, field in (
            ("Background", "cardColor"), ("Text", "cardTextColor"), ("Muted text", "cardMutedColor"),
            ("Bar track", "barTrackColor"), ("Percentage", "percentageColor"),
            ("Pct. shadow", "percentageShadowColor"),
        ):
            self._colorRow(cardsFrame, title, field)
        self._fontRow(cardsFrame, "Font", "cardFontFamily")

        self._tabFrames = {
            "design": designFrame, "needle": needleFrame, "zones": zonesFrame, "scale": scaleFrame,
            "bars": barsFrame, "cards": cardsFrame,
        }
        labels = {
            "design": "Design", "needle": "Needle", "zones": "Zones", "scale": "Scale & text",
            "bars": "Bars & LEDs", "cards": "Cards",
        }
        if self._appScope:
            testingFrame = tk.Frame(content, bg=BG_DARK)
            self._buildTestsTab(testingFrame)
            self._tabFrames = {"view": viewFrame, "profiles": profilesFrame, **self._tabFrames, "testing": testingFrame}
            labels = {"view": "View", "profiles": "Profiles", **labels, "testing": "Testing"}

        for key in self._tabFrames:
            self._addNavButton(nav, key, labels[key])

        updateGaugeTabsState()
        self._showTab(self._activeTab if gaugeTabsEnabled() or self._activeTab not in GAUGE_TABS else self._homeTab)

    def _setDesignValue(self, field: str, value) -> None:
        self._context.setDesign(self._context.design().replacing(**{field: value}))

    def _colorRow(self, parent: tk.Frame, title: str, field: str) -> None:
        context = self._context
        addColorPickerRow(
            parent, title, lambda: gaugeColors.resolvedColor(context, field),
            lambda: getattr(context.design(), field), lambda value: self._setDesignValue(field, value),
            self._onChange, self._window,
        )

    def _fontRow(self, parent: tk.Frame, title: str, field: str) -> None:
        context = self._context
        addFontPickerRow(
            parent, title, lambda: getattr(context.design(), field),
            lambda value: self._setDesignValue(field, value), self._onChange,
        )

    def _buildZoneRows(self, parent: tk.Frame) -> None:
        context = self._context

        def setThreshold(field: str, value: int) -> None:
            context.setZones(context.zones().replacing(**{field: value}))

        def setZoneColor(field: str, value: str) -> None:
            chosen = getattr(context.defaultZones(), field) if value == "auto" else value
            context.setZones(context.zones().replacing(**{field: chosen}))

        self._colorRow(parent, "Mono accent", "accentColor")
        for title, field in (("Yellow from", "warnThreshold"), ("Red from", "criticalThreshold")):
            addNumberRow(
                parent, title, lambda f=field: getattr(context.zones(), f),
                lambda value, f=field: setThreshold(f, value), self._onChange, 0, context.gdiMax(),
            )
        for title, field in (("Safe zone", "safeColor"), ("Yellow zone", "warnColor"), ("Red zone", "criticalColor")):
            addColorPickerRow(
                parent, title, lambda f=field: getattr(context.zones(), f), lambda f=field: getattr(context.zones(), f),
                lambda value, f=field: setZoneColor(f, value), self._onChange, self._window,
            )

    def _buildScaleTab(self, parent: tk.Frame) -> None:
        context = self._context
        self._sectionTitle(parent, "Scale & text")

        def setLabelText(text: str) -> None:
            text = text.strip().replace("\\n", "\n")
            self._setDesignValue("labelText", text or "auto")

        def labelTextForEditing() -> str:
            text = context.design().labelText
            return "" if text == "auto" else text.replace("\n", "\\n")

        addTextRow(parent, "Label text", labelTextForEditing, setLabelText, self._onChange)
        self._fontRow(parent, "Label font", "labelFontFamily")
        self._colorRow(parent, "Label color", "labelColor")
        addNumberRow(
            parent, "Steps (0=auto)", lambda: context.design().majorSteps,
            lambda value: self._setDesignValue("majorSteps", clampedMajorSteps(value)), self._onChange,
            0, MAJOR_STEPS_MAX,
        )
        for title, field in (
            ("Show ticks", "showTicks"), ("Show numbers", "showNumbers"),
            ("Show label", "showLabel"), ("Show readout", "showReadout"),
            ("Show zone sector", "showZoneSector"), ("Show glow", "showGlow"),
        ):
            addCheckRow(
                parent, title, lambda f=field: getattr(context.design(), f),
                lambda value, f=field: self._setDesignValue(f, value), self._onChange,
            )

    def _sectionTitle(self, parent: tk.Frame, title: str) -> None:
        tk.Label(
            parent, text=title, bg=BG_DARK, fg=FG_HEADER,
            font=("Consolas", 10, "bold"), anchor="w", padx=14,
        ).pack(fill="x", pady=(2, 8))

    def _addNavButton(self, nav: tk.Frame, key: str, label: str) -> None:
        button = tk.Button(
            nav, text=label, command=lambda: self._showTab(key),
            bg=BG_CARD, fg=FG_MUTED, activebackground=BAR_BG, activeforeground=FG_HEADER,
            disabledforeground="#4a4d5e", font=("Consolas", 9), relief="flat", bd=0,
            anchor="w", padx=14, pady=8, cursor="hand2",
        )
        button.pack(fill="x")
        self._navButtons[key] = button

    def _showTab(self, key: str) -> None:
        self._activeTab = key
        for tabKey, frame in self._tabFrames.items():
            frame.pack_forget()
        self._tabFrames[key].pack(fill="both", expand=True, padx=(4, 10), pady=10)
        for navKey, button in self._navButtons.items():
            button.configure(bg=(BAR_BG if navKey == key else BG_CARD), fg=(FG_HEADER if navKey == key else FG_MUTED))

    def _buildProfilesTab(self, parent: tk.Frame) -> None:
        context = self._context
        self._sectionTitle(parent, "Profiles")

        profileVar = tk.StringVar(value=context.activeProfile())

        def applyProfile() -> None:
            context.setActiveProfile(profileVar.get())
            self.reopen()

        addDropdown(
            parent, profileVar,
            [(name, name) for name in context.profileNames()],
            applyProfile,
        )

        tk.Label(
            parent, text="Rename current profile", bg=BG_DARK, fg=FG_MUTED,
            font=("Consolas", 8), anchor="w", padx=14,
        ).pack(fill="x", pady=(10, 2))

        renameRow = tk.Frame(parent, bg=BG_DARK)
        renameRow.pack(fill="x", padx=14, pady=(0, 2))

        renameVar = tk.StringVar(value=context.activeProfile())
        tk.Entry(
            renameRow, textvariable=renameVar, bg=BG_CARD, fg=FG_HEADER, insertbackground=FG_HEADER,
            relief="flat", font=("Consolas", 9),
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        renameWarningLabel = tk.Label(
            parent, text="A profile with that name already exists",
            bg=BG_DARK, fg=COLOR_RED, font=("Consolas", 8), anchor="w", padx=14,
        )

        def renameActiveProfile() -> None:
            newName = renameVar.get().strip()
            if not newName or newName == context.activeProfile():
                return
            if newName in context.profileNames():
                renameWarningLabel.pack(fill="x", pady=(0, 4), after=renameRow)
                return
            context.renameProfile(context.activeProfile(), newName)
            self.reopen()

        tk.Button(
            renameRow, text="✎ Rename", command=renameActiveProfile, bg=BG_CARD, fg=FG_HEADER,
            activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
            relief="flat", padx=8,
        ).pack(side="left")

        tk.Label(
            parent, text="New profile from the current one", bg=BG_DARK, fg=FG_MUTED,
            font=("Consolas", 8), anchor="w", padx=14,
        ).pack(fill="x", pady=(10, 2))

        newProfileRow = tk.Frame(parent, bg=BG_DARK)
        newProfileRow.pack(fill="x", padx=14, pady=(0, 2))

        nameVar = tk.StringVar()
        tk.Entry(
            newProfileRow, textvariable=nameVar, bg=BG_CARD, fg=FG_HEADER, insertbackground=FG_HEADER,
            relief="flat", font=("Consolas", 9),
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))

        warningLabel = tk.Label(
            parent, text="A profile with that name already exists",
            bg=BG_DARK, fg=COLOR_RED, font=("Consolas", 8), anchor="w", padx=14,
        )

        def saveAsNewProfile() -> None:
            name = nameVar.get().strip()
            if not name:
                return
            if name in context.profileNames():
                warningLabel.pack(fill="x", pady=(0, 4), after=newProfileRow)
                return
            context.createProfile(name)
            self.reopen()

        tk.Button(
            newProfileRow, text="Create", command=saveAsNewProfile, bg=BG_CARD, fg=FG_HEADER,
            activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
            relief="flat", padx=8,
        ).pack(side="left")

        def deleteActiveProfile() -> None:
            context.deleteProfile(context.activeProfile())
            self.reopen()

        deleteBtn = tk.Button(
            parent, text="Delete current profile", command=deleteActiveProfile, bg=BG_CARD, fg=FG_HEADER,
            activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
            relief="flat", padx=8,
        )
        deleteBtn.pack(anchor="w", padx=14, pady=(12, 6))
        if len(context.profileNames()) <= 1:
            deleteBtn.configure(state="disabled")

    def _pressHoldRev(self) -> None:
        wasActive = self._previews.holdRevActive()
        self._previews.startHoldRev()
        if not wasActive:
            self._onChange()

    def _buildTestsTab(self, parent: tk.Frame) -> None:
        self._sectionTitle(parent, "Testing")
        demoVar = tk.BooleanVar(value=self._previews.demoActive())

        def applyDemo() -> None:
            self._previews.setDemo(demoVar.get())
            self._onChange()

        tk.Checkbutton(
            parent, text="Simulate values (automatic sweep)", variable=demoVar, command=applyDemo,
            bg=BG_DARK, fg=FG_HEADER, selectcolor=BG_CARD, activebackground=BG_DARK,
            activeforeground=FG_HEADER, font=("Consolas", 9), anchor="w", padx=14,
            highlightthickness=0,
        ).pack(fill="x")

        holdBtn = tk.Button(
            parent, text="Hold to raise the GDI count", bg=BG_CARD, fg=FG_HEADER,
            activebackground=BG_CARD, activeforeground=FG_HEADER, font=("Consolas", 9),
            relief="flat", padx=8, pady=6,
        )
        holdBtn.pack(fill="x", padx=14, pady=(10, 6))
        holdBtn.bind("<ButtonPress-1>", lambda e: self._pressHoldRev())
        holdBtn.bind("<ButtonRelease-1>", lambda e: self._previews.stopHoldRev())

        fixedActive, fixedValue = self._previews.fixed()
        fixedActiveVar = tk.BooleanVar(value=fixedActive)
        fixedValueVar = tk.IntVar(value=fixedValue)

        def applyFixed(_=None) -> None:
            self._previews.setFixed(fixedActiveVar.get(), fixedValueVar.get())
            self._onChange()

        tk.Checkbutton(
            parent, text="Lock to a fixed value", variable=fixedActiveVar, command=applyFixed,
            bg=BG_DARK, fg=FG_HEADER, selectcolor=BG_CARD, activebackground=BG_DARK,
            activeforeground=FG_HEADER, font=("Consolas", 9), anchor="w", padx=14,
            highlightthickness=0,
        ).pack(fill="x", pady=(12, 0))

        fixedRow = tk.Frame(parent, bg=BG_DARK)
        fixedRow.pack(fill="x", padx=14)
        tk.Scale(
            fixedRow, from_=0, to=self._context.gdiMax(), resolution=FIXED_SIM_RESOLUTION,
            orient="horizontal", variable=fixedValueVar, command=applyFixed,
            bg=BG_DARK, fg=FG_HEADER, troughcolor=BG_CARD, highlightthickness=0,
            activebackground=BG_CARD, font=("Consolas", 8), showvalue=True,
        ).pack(fill="x")
