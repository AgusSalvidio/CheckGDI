"""Builds the per-process UI cards shown in the monitor window body: a slim bar-style
card, or a resizable gauge card with its own analog/digital tachometer canvas."""

import tkinter as tk
from dataclasses import dataclass

from src.ui.palette import BG_DARK, BG_CARD, FG_HEADER, FG_MUTED, BAR_BG
from src.ui import gaugeWidget
from src.core.gaugeDesign import GaugeDesign
from src.core.process import Process

MIN_GAUGE_SIDE = 120


@dataclass(frozen=True)
class CardColors:
    """The colors and font a card is drawn with: the design's own, or the card defaults for "auto"."""

    card: str
    text: str
    muted: str
    track: str
    percentage: str
    percentageShadow: str
    font: str

    @classmethod
    def of(cls, design: GaugeDesign) -> "CardColors":
        return cls(
            card=design.orDefault("cardColor", BG_CARD), text=design.orDefault("cardTextColor", FG_HEADER),
            muted=design.orDefault("cardMutedColor", FG_MUTED), track=design.orDefault("barTrackColor", BAR_BG),
            percentage=design.orDefault("percentageColor", FG_HEADER),
            percentageShadow=design.orDefault("percentageShadowColor", BG_DARK),
            font=design.orDefault("cardFontFamily", "Consolas"),
        )


def _renderCardHeader(card: tk.Widget, process: Process, colors: CardColors, displayName: str) -> None:
    tk.Label(
        card, text=displayName,
        bg=colors.card, fg=colors.text,
        font=(colors.font, 10, "bold"), anchor="w",
    ).pack(anchor="w")

    tk.Label(
        card, text=f"{process.name}  ·  PID  {process.pid}",
        bg=colors.card, fg=colors.muted,
        font=(colors.font, 8), anchor="w",
    ).pack(anchor="w")


def _addDetachButton(parent: tk.Widget, colors: CardColors, onDetach) -> tk.Button:
    return tk.Button(
        parent, text="⧉", command=onDetach, bg=colors.card, fg=colors.muted, activebackground=colors.card,
        activeforeground=colors.text, font=(colors.font, 9), relief="flat", bd=0, padx=4, pady=0, cursor="hand2",
    )


class BarCard:
    """A slim card: the process name and PID, its count in the zone color and, optionally, a progress bar."""

    def __init__(self, body: tk.Widget, process: Process, count: int, context, onDetach=None) -> None:
        self._context = context
        self._colors = colors = CardColors.of(context.design())
        self._count = count

        card = tk.Frame(body, bg=colors.card, padx=10, pady=6)
        card.pack(fill="x", pady=3)

        top = tk.Frame(card, bg=colors.card)
        top.pack(fill="x")

        # GDI count — packed first so it always keeps its space when resizing
        self._countLabel = tk.Label(
            top, text=str(count),
            bg=colors.card, fg=context.design().zones.colorFor(count),
            font=(colors.font, 16, "bold"), anchor="e",
        )
        self._countLabel.pack(side="right", anchor="center")
        if onDetach is not None:
            _addDetachButton(top, colors, onDetach).pack(side="right", anchor="n", padx=(0, 6))

        left = tk.Frame(top, bg=colors.card)
        left.pack(side="left", anchor="w", fill="x", expand=True)
        _renderCardHeader(left, process, colors, context.displayNameFor(process))

        self._bar: tk.Canvas | None = None
        if context.showBar():
            barHeight = 16 if context.showPercentage() else 6
            self._bar = tk.Canvas(card, height=barHeight, highlightthickness=0, bg=colors.track)
            self._bar.pack(fill="x", pady=(4, 0))
            self._bar.bind("<Configure>", lambda e: self._drawBar())

    def show(self, count: int) -> None:
        self._count = count
        self._countLabel.configure(text=str(count), fg=self._context.design().zones.colorFor(count))
        self._drawBar()

    def _drawBar(self) -> None:
        if self._bar is None:
            return
        context = self._context
        drawBar(
            self._bar, min(self._count / context.gdiMax(), 1.0), context.design().zones.colorFor(self._count),
            context.showPercentage(), self._colors,
        )


def drawBar(canvas: tk.Canvas, fillPct: float, color: str, showPercentage: bool, colors: CardColors) -> None:
    if not canvas.winfo_exists():
        return
    canvas.delete("all")
    w, h = canvas.winfo_width(), canvas.winfo_height()
    canvas.create_rectangle(0, 0, w, h, fill=colors.track, outline="")
    fillW = int(w * fillPct)
    if fillW > 0:
        canvas.create_rectangle(0, 0, fillW, h, fill=color, outline="")
    if showPercentage:
        label = f"{fillPct * 100:.1f}%"
        cx, cy = w // 2, h // 2
        # Shadow pass for readability over both light fill and dark background
        canvas.create_text(
            cx + 1, cy + 1, text=label, fill=colors.percentageShadow, font=(colors.font, 8, "bold"), anchor="center",
        )
        canvas.create_text(cx, cy, text=label, fill=colors.percentage, font=(colors.font, 8, "bold"), anchor="center")


class GaugeCard:
    """A resizable card with its own analog or digital tachometer; in compact mode, only the tachometer."""

    def __init__(self, body: tk.Widget, process: Process, count: int, context, compact: bool = False,
                 onDetach=None) -> None:
        self._context = context
        self._count = count
        colors = CardColors.of(context.design())
        pad = 0 if compact else 10
        card = tk.Frame(body, bg=colors.card, padx=pad, pady=(0 if compact else 6))
        card.pack(fill="both", expand=True, pady=(0 if compact else 3))

        if not compact:
            _renderCardHeader(card, process, colors, context.displayNameFor(process))
            if onDetach is not None:
                _addDetachButton(card, colors, onDetach).place(relx=1.0, rely=0.0, anchor="ne")

        self._gaugeArea = tk.Frame(card, bg=colors.card)
        self._gaugeArea.pack(fill="both", expand=True, pady=(0, 0) if compact else (8, 2))

        # relwidth/relheight keep the canvas exactly the size of its container at all times —
        # no manual re-placement needed, so there's no risk of it lagging or going stale.
        self._canvas = tk.Canvas(self._gaugeArea, highlightthickness=0, bg=colors.card)
        self._canvas.place(x=0, y=0, relwidth=1, relheight=1)
        # event.width/height are the container's own dimensions — reliable even mid-resize,
        # unlike querying the canvas's winfo_width()/height() which can lag or ping-pong.
        self._gaugeArea.bind("<Configure>", lambda e: self._draw(e.width, e.height))

    def show(self, count: int) -> None:
        self._count = count
        width, height = self._gaugeArea.winfo_width(), self._gaugeArea.winfo_height()
        if width > 1 and height > 1:  # Not laid out yet: its first <Configure> draws it
            self._draw(width, height)

    def _draw(self, width: int, height: int) -> None:
        if not self._canvas.winfo_exists():
            return
        gaugeWidget.draw(
            self._canvas, max(width, MIN_GAUGE_SIDE), max(height, MIN_GAUGE_SIDE), self._count,
            self._context.gdiMax(), self._context.design(),
        )


def layoutOf(context, processes: list[Process]) -> tuple:
    """Everything the cards of these processes are built from except their counts. While it stays the
    same, the cards can be kept and just shown the new counts, instead of being built again."""
    return (
        tuple((process.pid, process.name, context.displayNameFor(process)) for process in processes),
        context.viewStyle(), context.design(), context.showBar(), context.showPercentage(), context.gdiMax(),
    )
