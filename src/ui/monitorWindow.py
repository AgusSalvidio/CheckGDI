import time
import tkinter as tk

from src.ui.palette import BG_DARK, BG_CARD, FG_HEADER, FG_MUTED, FG_EMPTY
from src.ui import cards
from src.ui import gaugeWidget
from src.ui.settingsDialog import SettingsDialog
from src.ui.processWindow import ProcessWindow
from src.core.process import Process
from src.core.processChecker import ProcessChecker
from src.core.resultSources import ResultSources

GEOMETRY_SAVE_DELAY_MS = 600
BARS_VIEW_MINSIZE = (280, 100)
GAUGE_VIEW_MINSIZE = (140, 140)  # square, so it doesn't fight the single-gauge square enforcement
RECT_GAUGE_VIEW_MINSIZE = (280, 120)  # wide horizontal band styles (e.g. jdm), no aspect lock


class MonitorWindow(tk.Tk):
    def __init__(self, context) -> None:
        super().__init__()
        self._context = context
        self._checker = ProcessChecker.workingWith(context)
        self._sources = ResultSources(
            live=self._checker.checkAll,
            pollIntervalMs=lambda: context.pollInterval() * 1000,
            gdiMax=context.gdiMax,
        )
        self._afterId: str | None = None
        self._processWindows: dict[int, ProcessWindow] = {}
        self._geometrySaveAfterId: str | None = None

        self.title("GDI Monitor")
        self.attributes("-topmost", True)
        self.resizable(True, True)
        self.minsize(*BARS_VIEW_MINSIZE)
        self.configure(bg=BG_DARK)

        self._aspectLocked = False
        self._resizeGuard = False
        self._compactMode = False

        self._settingsDialog = SettingsDialog(
            self, self._context, onChange=self._refresh,
            getDemoMode=self._sources.demoActive, setDemoMode=self._setDemoMode,
            startHoldRev=self._startHoldRev, stopHoldRev=self._sources.stopHoldRev,
            getFixedSim=self._sources.fixed, setFixedSim=self._setFixedSim,
        )

        self._buildUI()
        savedGeometry = self._context.windowGeometry()
        if savedGeometry:
            self.geometry(savedGeometry)
        self.bind("<Configure>", self._onConfigure)
        self.protocol("WM_DELETE_WINDOW", self._onClose)
        self.after(0, self._refresh)

    # ── UI construction ───────────────────────────────────────────────────────

    def _buildUI(self) -> None:
        self._header = tk.Frame(self, bg=BG_DARK)
        self._header.pack(fill="x")

        tk.Label(
            self._header,
            text="GDI Monitor",
            bg=BG_DARK, fg=FG_HEADER,
            font=("Consolas", 11, "bold"),
            anchor="w", pady=8, padx=12,
        ).pack(side="left", fill="x", expand=True)

        tk.Button(
            self._header, text="⚙", command=self._settingsDialog.open,
            bg=BG_DARK, fg=FG_MUTED, activebackground=BG_CARD, activeforeground=FG_HEADER,
            font=("Consolas", 11), relief="flat", bd=0, padx=10, cursor="hand2",
        ).pack(side="right", padx=(0, 8))

        self._body = tk.Frame(self, bg=BG_DARK)
        self._body.pack(fill="both", expand=True, padx=10, pady=(0, 4))

        self._footer = tk.Label(
            self, text="",
            bg=BG_DARK, fg=FG_EMPTY,
            font=("Consolas", 8),
            anchor="e", padx=10, pady=4,
        )
        self._footer.pack(fill="x")

        # Floating gear used instead of the header in compact mode, so it costs no layout space.
        self._overlayGear = tk.Button(
            self, text="⚙", command=self._settingsDialog.open,
            bg=BG_DARK, fg=FG_MUTED, activebackground=BG_CARD, activeforeground=FG_HEADER,
            font=("Consolas", 9), relief="flat", bd=0, padx=4, pady=1, cursor="hand2",
        )

    def _setCompactMode(self, compact: bool) -> None:
        """Compact mode drops the title bar/footer/card header so a single round gauge
        can fill almost the entire window, keeping only a tiny floating gear button."""
        if compact == self._compactMode:
            return
        self._compactMode = compact
        if compact:
            self._header.pack_forget()
            self._footer.pack_forget()
            self._body.pack_configure(padx=1, pady=1)
            self._overlayGear.place(relx=1.0, rely=0.0, x=-2, y=2, anchor="ne")
            self._overlayGear.lift()
        else:
            self._overlayGear.place_forget()
            self._body.pack_configure(padx=10, pady=(0, 4))
            self._header.pack(fill="x")
            self._footer.pack(fill="x")

    def _setDemoMode(self, enabled: bool) -> None:
        self._sources.setDemo(enabled)
        self._refresh()

    def _startHoldRev(self) -> None:
        wasActive = self._sources.holdRevActive()
        self._sources.startHoldRev()
        if not wasActive:
            self._refresh()

    def _setFixedSim(self, active: bool, value: int) -> None:
        self._sources.setFixed(active, value)
        self._refresh()

    def _renderProcess(self, process: Process, count: int, compact: bool) -> None:
        if self._context.viewStyle() == "gauge":
            if gaugeWidget.isRectangularStyle(self._context.gaugeStyle()):
                self.minsize(*RECT_GAUGE_VIEW_MINSIZE)
            else:
                self.minsize(*GAUGE_VIEW_MINSIZE)
            cards.renderGaugeCard(
                self._body, process, count, self._context, compact=compact, onDetach=lambda: self._detach(process),
            )
        else:
            self.minsize(*BARS_VIEW_MINSIZE)
            cards.renderBarCard(self._body, process, count, self._context, onDetach=lambda: self._detach(process))

    def _applyAspectLock(self, singleGauge: bool) -> None:
        """Keeps the window square while a single round gauge is shown, so resizing it
        doesn't create empty space around the (always circular) dial. Tk's wm_aspect is
        not honored by the Windows window manager, so this is enforced manually by
        clamping the window to a square on every resize — see _onConfigure(). Bars view
        and multi-process gauge layouts resize freely."""
        wasLocked = self._aspectLocked
        self._aspectLocked = singleGauge
        if singleGauge and not wasLocked:
            self.update_idletasks()
            self._squareTo(min(self.winfo_width(), self.winfo_height()))

    def _onConfigure(self, event: tk.Event) -> None:
        if event.widget is not self:
            return
        self._scheduleGeometrySave()
        if not self._aspectLocked or self._resizeGuard:
            return
        if event.width == event.height:
            return
        self.after_idle(self._squareTo, min(event.width, event.height))

    def _squareTo(self, size: int) -> None:
        self._resizeGuard = True
        self.geometry(f"{size}x{size}")
        self.after_idle(self._clearResizeGuard)

    def _clearResizeGuard(self) -> None:
        self._resizeGuard = False

    def _scheduleGeometrySave(self) -> None:
        if self._geometrySaveAfterId is not None:
            self.after_cancel(self._geometrySaveAfterId)
        self._geometrySaveAfterId = self.after(GEOMETRY_SAVE_DELAY_MS, self._saveGeometry)

    def _saveGeometry(self) -> None:
        self._geometrySaveAfterId = None
        self._context.setWindowGeometry(self.geometry())

    def _onClose(self) -> None:
        if self._geometrySaveAfterId is not None:
            self.after_cancel(self._geometrySaveAfterId)
            self._geometrySaveAfterId = None
        self._saveGeometry()
        self.destroy()

    # ── Detached process windows ──────────────────────────────────────────────

    def _detach(self, process: Process) -> None:
        self._context.detach(process)
        self._refresh()

    def _reattach(self, process: Process) -> None:
        self._context.reattach(process)
        self._refresh()

    def _syncProcessWindows(self, readings: list[tuple[Process, int]]) -> None:
        """Opens a window for each detached process, updates the ones that stay and closes the rest."""
        counts = {process.pid: (process, count) for process, count in readings}
        for pid in [pid for pid in self._processWindows if pid not in counts or not self._context.isDetached(counts[pid][0])]:
            self._processWindows.pop(pid).destroy()
        for process, count in readings:
            windowContext = self._context.windowContextFor(process)
            if windowContext is None:
                continue
            if process.pid not in self._processWindows:
                self._processWindows[process.pid] = ProcessWindow(self, windowContext, process, self._reattach)
            self._processWindows[process.pid].show(process, count)

    # ── Refresh loop ──────────────────────────────────────────────────────────

    def _refresh(self) -> None:
        if self._afterId is not None:
            self.after_cancel(self._afterId)
            self._afterId = None

        for widget in self._body.winfo_children():
            widget.destroy()

        reading = self._sources.read()
        self._syncProcessWindows(reading.results)
        results = [(process, count) for process, count in reading.results if not self._context.isDetached(process)]
        singleGauge = len(results) == 1 and self._context.viewStyle() == "gauge"
        self.title(self._context.windowTitleFor([process for process, _ in results]))
        squareLock = singleGauge and not gaugeWidget.isRectangularStyle(self._context.gaugeStyle())
        self._applyAspectLock(squareLock)
        self._setCompactMode(singleGauge)

        if not results:
            tk.Label(
                self._body,
                text="Todos los procesos están en ventanas propias" if reading.results else "No process found",
                bg=BG_DARK, fg=FG_EMPTY,
                font=("Consolas", 10), pady=12,
            ).pack()
        else:
            for process, count in results:
                self._renderProcess(process, count, singleGauge)

        if reading.note is not None:
            self._footer.config(text=reading.note)
        else:
            self._footer.config(
                text=f"updated {time.strftime('%H:%M:%S')}  ·  every {self._context.pollInterval()}s"
            )
        if reading.intervalMs is not None:
            self._afterId = self.after(reading.intervalMs, self._refresh)
