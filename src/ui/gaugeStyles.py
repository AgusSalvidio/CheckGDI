"""The gauge styles there are. Each one is an object that knows its name, its own colors and how to draw itself."""

from src.core.gaugeDesign import GaugeDesign
from src.ui.gauges.analogGauge import AnalogGauge
from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from src.ui.gauges.digitalGauge import DigitalGauge
from src.ui.gauges.gaugeStyle import GaugeStyle
from src.ui.gauges.grandPrixGauge import GrandPrixGauge
from src.ui.gauges.jdmGauge import JdmGauge
from src.ui.gauges.look import Look
from src.ui.gauges.telemetryGauge import TelemetryGauge


def _analog(key: str, label: str) -> AnalogGauge:
    return AnalogGauge(key, label, ANALOG_GAUGE_SPECS[key])


GAUGE_STYLES: tuple[GaugeStyle, ...] = (
    _analog("classic", "Classic"),
    _analog("retro", "Retro"),
    _analog("veglia", "Veglia"),
    _analog("ferrari", "Italian"),
    _analog("aston", "British"),
    _analog("american", "American"),
    _analog("amber", "Amber"),
    _analog("german", "German"),
    JdmGauge(),
    TelemetryGauge(),
    DigitalGauge(),
    GrandPrixGauge(),
)


def styleOf(key: str) -> GaugeStyle:
    """The style with that key; an unknown one draws as the classic dial."""
    return next((style for style in GAUGE_STYLES if style.key == key), GAUGE_STYLES[0])


def lookOf(design: GaugeDesign) -> Look:
    """The design as its own gauge style shows it."""
    return Look(design, styleOf(design.gaugeStyle))


def choices() -> tuple[tuple[str, str], ...]:
    """(key, label) pairs in the order the dialog lists them."""
    return tuple((style.key, style.label) for style in GAUGE_STYLES)


def isRectangular(key: str) -> bool:
    """Wide bands, as opposed to circular dials: the window must not force them into a square."""
    return styleOf(key).isRectangular
