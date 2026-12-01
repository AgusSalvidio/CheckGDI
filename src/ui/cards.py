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
        resolved = gaugeWidget.resolved
        return cls(
            card=resolved(design.cardColor, BG_CARD), text=resolved(design.cardTextColor, FG_HEADER),
            muted=resolved(design.cardMutedColor, FG_MUTED), track=resolved(design.barTrackColor, BAR_BG),
            percentage=resolved(design.percentageColor, FG_HEADER),
            percentageShadow=resolved(design.percentageShadowColor, BG_DARK),
            font=resolved(design.cardFontFamily, "Consolas"),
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


def renderBarCard(body: tk.Widget, process: Process, count: int, context, onDetach=None) -> None:
    colors = CardColors.of(context.design())
    color = context.zones().colorFor(count)
    pct = min(count / context.gdiMax(), 1.0)

    card = tk.Frame(body, bg=colors.card, padx=10, pady=6)
    card.pack(fill="x", pady=3)

    top = tk.Frame(card, bg=colors.card)
    top.pack(fill="x")

    # GDI count — packed first so it always keeps its space when resizing
    tk.Label(
        top, text=str(count),
        bg=colors.card, fg=color,
        font=(colors.font, 16, "bold"), anchor="e",
    ).pack(side="right", anchor="center")
    if onDetach is not None:
        _addDetachButton(top, colors, onDetach).pack(side="right", anchor="n", padx=(0, 6))

    left = tk.Frame(top, bg=colors.card)
    left.pack(side="left", anchor="w", fill="x", expand=True)
    _renderCardHeader(left, process, colors, context.displayNameFor(process))

    if context.showBar():
        barHeight = 16 if context.showPercentage() else 6
        bar = tk.Canvas(card, height=barHeight, highlightthickness=0, bg=colors.track)
        bar.pack(fill="x", pady=(4, 0))
        bar.bind(
            "<Configure>",
            lambda e, b=bar, p=pct, c=color: drawBar(b, p, c, context.showPercentage(), colors),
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


def renderGaugeCard(body: tk.Widget, process: Process, count: int, context, compact: bool = False,
                     onDetach=None) -> None:
    colors = CardColors.of(context.design())
    pad = 0 if compact else 10
    card = tk.Frame(body, bg=colors.card, padx=pad, pady=(0 if compact else 6))
    card.pack(fill="both", expand=True, pady=(0 if compact else 3))

    if not compact:
        _renderCardHeader(card, process, colors, context.displayNameFor(process))
        if onDetach is not None:
            _addDetachButton(card, colors, onDetach).place(relx=1.0, rely=0.0, anchor="ne")

    gaugeArea = tk.Frame(card, bg=colors.card)
    gaugeArea.pack(fill="both", expand=True, pady=(0, 0) if compact else (8, 2))

    # relwidth/relheight keep the canvas exactly the size of its container at all times —
    # no manual re-placement needed, so there's no risk of it lagging or going stale.
    gauge = tk.Canvas(gaugeArea, highlightthickness=0, bg=colors.card)
    gauge.place(x=0, y=0, relwidth=1, relheight=1)
    gaugeArea.bind("<Configure>", lambda e, g=gauge: _onGaugeAreaResize(g, e, count, context))


def _onGaugeAreaResize(canvas: tk.Canvas, event: "tk.Event", count: int, context) -> None:
    if not canvas.winfo_exists():
        return
    # event.width/height are the container's own dimensions — reliable even mid-resize,
    # unlike querying the canvas's winfo_width()/height() which can lag or ping-pong.
    width = max(event.width, MIN_GAUGE_SIDE)
    height = max(event.height, MIN_GAUGE_SIDE)
    drawGauge(canvas, width, height, count, context)


def drawGauge(canvas: tk.Canvas, width: int, height: int, count: int, context) -> None:
    if not canvas.winfo_exists():
        return
    gaugeWidget.draw(canvas, width, height, count, context.gdiMax(), context.design())
