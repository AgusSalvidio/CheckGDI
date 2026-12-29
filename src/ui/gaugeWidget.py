import tkinter as tk

from src.core.gaugeDesign import GaugeDesign
from src.ui import gaugeStyles
from src.ui.reusingCanvas import ReusingCanvas


def draw(target: tk.Canvas, width: int, height: int, count: int, gdiMax: int, design: GaugeDesign) -> None:
    """Draws the gauge of the design on the canvas, replacing the one it had."""
    if not target.winfo_exists():
        return
    canvas = ReusingCanvas.on(target)
    canvas.begin()
    try:
        if width >= 20 and height >= 20:
            gaugeStyles.styleOf(design.gaugeStyle).draw(canvas, width, height, count, gdiMax, design)
    finally:
        canvas.end()
