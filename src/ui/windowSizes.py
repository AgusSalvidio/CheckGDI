"""The kinds of view a window can show and the smallest size each one can be drawn in, the same for the monitor
window and for the separate process windows."""

from src.ui import gaugeStyles

_MINIMUM_SIZES = {
    "bars": (280, 100),
    "round": (140, 140),  # square, so it doesn't fight the single-gauge square enforcement
    "rect": (280, 120),  # wide horizontal band styles (jdm, telemetry), no aspect lock
}


def viewOf(context) -> str:
    """Which view `context` shows: "bars", a "round" gauge or a wide "rect" band."""
    if context.viewStyle() != "gauge":
        return "bars"
    return "rect" if gaugeStyles.isRectangular(context.design().gaugeStyle) else "round"


def minimumSizeOf(view: str) -> tuple[int, int]:
    return _MINIMUM_SIZES[view]
