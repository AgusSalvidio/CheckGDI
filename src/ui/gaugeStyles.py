"""The list of gauge styles: the one place that says which exist, how the dialog names them and what
shape they have. How each is drawn lives in gaugeWidget."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GaugeStyle:
    key: str
    label: str
    shape: str  # "analog" (a dial with a needle), "bar" (a wide band) or "ring" (a progress arc)


GAUGE_STYLES = (
    GaugeStyle("classic", "Clásico", "analog"),
    GaugeStyle("retro", "Retro", "analog"),
    GaugeStyle("veglia", "Veglia", "analog"),
    GaugeStyle("ferrari", "Italiano", "analog"),
    GaugeStyle("aston", "Británico", "analog"),
    GaugeStyle("compact", "Compacto", "analog"),
    GaugeStyle("american", "Americano", "analog"),
    GaugeStyle("amber", "Ámbar", "analog"),
    GaugeStyle("german", "Alemán", "analog"),
    GaugeStyle("jdm", "JDM", "bar"),
    GaugeStyle("telemetry", "Telemetría", "bar"),
    GaugeStyle("digital", "Digital", "ring"),
)


def choices() -> tuple[tuple[str, str], ...]:
    """(key, label) pairs in the order the dialog lists them."""
    return tuple((style.key, style.label) for style in GAUGE_STYLES)


def isAnalog(key: str) -> bool:
    """A dial with a needle. An unknown key counts as analog too, because it is drawn as the classic dial."""
    return not any(style.key == key and style.shape != "analog" for style in GAUGE_STYLES)


def isRectangular(key: str) -> bool:
    """Wide bands, as opposed to circular dials: the window must not force them into a square."""
    return any(style.key == key and style.shape == "bar" for style in GAUGE_STYLES)
