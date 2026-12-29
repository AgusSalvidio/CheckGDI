"""The list of needle styles: the one place that says which exist and how the dialog names them. How each is
drawn lives in gaugeWidget."""

from dataclasses import dataclass


@dataclass(frozen=True)
class NeedleStyle:
    key: str
    label: str


AUTO = NeedleStyle("auto", "Auto (style default)")  # each gauge style's own needle

NEEDLE_STYLES = (
    NeedleStyle("classic", "Classic"),
    NeedleStyle("sport", "Sport"),
    NeedleStyle("twin", "Twin rail"),
    NeedleStyle("line", "Line"),
    NeedleStyle("slim", "Slim (moto)"),
)


def choices() -> tuple[tuple[str, str], ...]:
    """(key, label) pairs in the order the dialog lists them, "auto" first."""
    return tuple((style.key, style.label) for style in (AUTO, *NEEDLE_STYLES))
