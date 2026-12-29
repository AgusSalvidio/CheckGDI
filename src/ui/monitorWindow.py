import time
import tkinter as tk

from src.ui.palette import BG_DARK, FG_HEADER, FG_EMPTY
from src.ui import cards
from src.ui import gaugeStyles, windowSizes
from src.ui.settingsDialog import SettingsDialog
from src.ui.processWindow import ProcessWindow
from src.ui.renameDialog import RenameDialog
from src.ui.toolButtons import ToolButtons
from src.applicationContext import APP_TITLE
from src.core.process import Process
from src.core.processChecker import ProcessChecker
from src.core.refreshCycle import RefreshCycle
from src.core.resultSources import ResultSources

GEOMETRY_SAVE_DELAY_MS = 600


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
        self._cycle = RefreshCycle(
            refresh=self._refreshOnce, schedule=self._scheduleRefresh, showError=self._showRefreshError,
            fallbackIntervalMs=lambda: context.pollInterval() * 1000,
        )
        self._processWindows: dict[int, ProcessWindow] = {}
        self._liveResults: list[tuple[Process, int]] = []  # the last reading of the real processes
        self._cards: list = []
        self._cardsLayout: tuple | None = None
        self._geometrySaveAfterId: str | None = None

        self.title(APP_TITLE)
        self.attributes("-topmost", True)
        self.resizable(True, True)
        self.minsize(*windowSizes.minimumSizeOf(windowSizes.viewOf(context)))
        self.configure(bg=BG_DARK)

        self._aspectLocked = False
        self._resizeGuard = False
        self._compactMode = False

        self._settingsDialog = SettingsDialog(self, self._context, onChange=self._refresh, previews=self._sources)
        self._groupProcesses: list[Process] = []
        self._renameDialog = RenameDialog(self, self._context, lambda: self._groupProcesses, self._refresh)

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
            text=APP_TITLE,
            bg=BG_DARK, fg=FG_HEADER,
            font=("Consolas", 11, "bold"),
            anchor="w", pady=8, padx=12,
        ).pack(side="left", fill="x", expand=True)

        ToolButtons(self._header, self._settingsDialog.open, self._renameDialog.open).pack(side="right", padx=(0, 8))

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
        self._overlayTools = ToolButtons(
            self, self._settingsDialog.open, self._renameDialog.open, fontSize=9, padx=4, pady=1,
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
            self._overlayTools.place(relx=1.0, rely=0.0, x=-2, y=2, anchor="ne")
            self._overlayTools.lift()
        else:
            self._overlayTools.place_forget()
            self._body.pack_configure(padx=10, pady=(0, 4))
            self._header.pack(fill="x")
            self._footer.pack(fill="x")

    def _renderProcess(self, process: Process, count: int, compact: bool):
        # The made-up process of the previews has no window of its own to go to.
        onDetach = None if process.isSimulated() else lambda: self._detach(process)
        self.minsize(*windowSizes.minimumSizeOf(windowSizes.viewOf(self._context)))
        if self._context.viewStyle() == "gauge":
            return cards.GaugeCard(
                self._body, process, count, self._context, compact=compact, onDetach=onDetach,
            )
        return cards.BarCard(self._body, process, count, self._context, onDetach=onDetach)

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
        if self._afterId is not None:
            self.after_cancel(self._afterId)
            self._afterId = None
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
                self._processWindows[process.pid] = ProcessWindow(
                    self, windowContext, process, self._reattach, self._refresh,
                )
            self._processWindows[process.pid].show(process, count)

    # ── Refresh loop ──────────────────────────────────────────────────────────

    def _refresh(self) -> None:
        self._cycle.run()

    def _refreshOnce(self) -> int | None:
        """Shows a new reading and returns the milliseconds until the next one (None for no other)."""
        startedAt = time.perf_counter()
        if self._afterId is not None:
            self.after_cancel(self._afterId)
            self._afterId = None

        reading = self._sources.read()
        if not reading.simulated:
            self._liveResults = reading.results
        # A preview only reads its made-up process: the separate windows keep the last count of their own, but they
        # can still be closed or change their design.
        self._syncProcessWindows(self._liveResults)
        results = [(process, count) for process, count in reading.results if not self._context.isDetached(process)]
        # The made-up process of the previews has no name to keep: it would be saved to disk.
        self._groupProcesses = [process for process, _ in results if not process.isSimulated()]
        singleGauge = len(results) == 1 and self._context.viewStyle() == "gauge"
        self.title(self._context.windowTitleFor([process for process, _ in results]))
        squareLock = singleGauge and not gaugeStyles.isRectangular(self._context.design().gaugeStyle)
        self._applyAspectLock(squareLock)
        self._setCompactMode(singleGauge)
        self._showCards(results, singleGauge, bool(reading.results))

        if reading.note is not None:
            self._footer.config(text=reading.note)
        else:
            self._footer.config(
                text=f"updated {time.strftime('%H:%M:%S')}  ·  every {self._context.pollInterval()}s"
            )
        if reading.intervalMs is not None:
            # The time this refresh took counts towards the interval, so the previews keep their pace.
            elapsedMs = int((time.perf_counter() - startedAt) * 1000)
            return max(reading.intervalMs - elapsedMs, 1)
        return None

    def _scheduleRefresh(self, delayMs: int) -> None:
        self._afterId = self.after(delayMs, self._refresh)

    def _showRefreshError(self, error: str) -> None:
        # Compact mode hides the footer, and the error must be seen.
        self._setCompactMode(False)
        self._footer.config(text=f"refresh failed · {error}")

    def _showCards(self, results: list[tuple[Process, int]], singleGauge: bool, anyProcess: bool) -> None:
        """Keeps the cards and just shows them the new counts while nothing else changed; rebuilding
        them on every reading would make the previews stutter."""
        layout = (cards.layoutOf(self._context, [process for process, _ in results]), singleGauge, anyProcess)
        if layout == self._cardsLayout:
            for card, (_, count) in zip(self._cards, results):
                card.show(count)
            return
        self._cardsLayout = layout
        for widget in self._body.winfo_children():
            widget.destroy()
        self._cards = []
        if not results:
            tk.Label(
                self._body,
                text="Every process is in a window of its own" if anyProcess else "No process found",
                bg=BG_DARK, fg=FG_EMPTY,
                font=("Consolas", 10), pady=12,
            ).pack()
            return
        for process, count in results:
            self._cards.append(self._renderProcess(process, count, singleGauge))
