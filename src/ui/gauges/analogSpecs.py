"""What makes each analog gauge style different from the others."""

from src.ui.gauges.analogGauge import AnalogGaugeSpec
from src.ui.gauges.gaugeStyle import THOUSANDS_LABEL
from src.ui.palette import (
    GAUGE_AMBER_BEZEL_DARK, GAUGE_AMBER_BEZEL_LIGHT, GAUGE_AMBER_FACE, GAUGE_AMBER_GLOW, GAUGE_AMBER_HUB,
    GAUGE_AMBER_NEEDLE, GAUGE_AMBER_NUMBER, GAUGE_AMBER_TICK, GAUGE_AMERICAN_BEZEL_DARK, GAUGE_AMERICAN_BEZEL_LIGHT,
    GAUGE_AMERICAN_FACE, GAUGE_AMERICAN_HUB, GAUGE_AMERICAN_NEEDLE, GAUGE_AMERICAN_NUMBER, GAUGE_AMERICAN_TICK,
    GAUGE_ASTON_BEZEL_DARK, GAUGE_ASTON_BEZEL_LIGHT, GAUGE_ASTON_FACE, GAUGE_ASTON_NEEDLE, GAUGE_ASTON_NUMBER,
    GAUGE_ASTON_TICK, GAUGE_BEZEL_INNER, GAUGE_BEZEL_OUTER, GAUGE_FACE, GAUGE_FERRARI_FACE, GAUGE_FERRARI_NEEDLE,
    GAUGE_FERRARI_NUMBER, GAUGE_FERRARI_TICK, GAUGE_GERMAN_BEZEL_DARK, GAUGE_GERMAN_BEZEL_LIGHT, GAUGE_GERMAN_FACE,
    GAUGE_GERMAN_HUB, GAUGE_GERMAN_NEEDLE, GAUGE_GERMAN_NUMBER, GAUGE_GERMAN_TICK, GAUGE_HUB, GAUGE_HUB_RING,
    GAUGE_NEEDLE, GAUGE_NEEDLE_TAIL, GAUGE_NUMBER, GAUGE_RETRO_BEZEL, GAUGE_RETRO_FACE, GAUGE_RETRO_NEEDLE,
    GAUGE_RETRO_NUMBER, GAUGE_RETRO_TICK, GAUGE_TICK, GAUGE_VEGLIA_BEZEL, GAUGE_VEGLIA_FACE, GAUGE_VEGLIA_NEEDLE,
    GAUGE_VEGLIA_NUMBER, GAUGE_VEGLIA_TICK,
)

ANALOG_GAUGE_SPECS: dict[str, AnalogGaugeSpec] = {
    "classic": AnalogGaugeSpec(
        bezelLight=GAUGE_BEZEL_OUTER, bezelDark=GAUGE_BEZEL_INNER, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_FACE, innerRingColor=None,
        tickColor=GAUGE_TICK, numberColor=GAUGE_NUMBER, fontFamily="Consolas", thinTicks=False,
        needleColor=GAUGE_NEEDLE, needleTailColor=GAUGE_NEEDLE_TAIL, needleLengthRatio=0.98,
        hubRingColor=GAUGE_HUB_RING, hubCapColor=GAUGE_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.26, labelFontRatio=0.09, numberFontRatio=0.13,
    ),
    "retro": AnalogGaugeSpec(
        bezelLight="#f2ecd8", bezelDark=GAUGE_RETRO_BEZEL, bezelRings=10,
        faceRadiusRatio=0.95, faceColor=GAUGE_RETRO_FACE, innerRingColor=GAUGE_RETRO_TICK,
        tickColor=GAUGE_RETRO_TICK, numberColor=GAUGE_RETRO_NUMBER, fontFamily="Georgia", thinTicks=True,
        needleColor=GAUGE_RETRO_NEEDLE, needleTailColor=GAUGE_RETRO_TICK, needleLengthRatio=0.98,
        hubRingColor=GAUGE_RETRO_BEZEL, hubCapColor=GAUGE_RETRO_TICK,
        labelText=THOUSANDS_LABEL, labelYRatio=0.24, labelFontRatio=0.08, numberFontRatio=0.12,
    ),
    "veglia": AnalogGaugeSpec(
        bezelLight=GAUGE_VEGLIA_BEZEL, bezelDark=GAUGE_BEZEL_INNER, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_VEGLIA_FACE, innerRingColor=GAUGE_VEGLIA_TICK,
        tickColor=GAUGE_VEGLIA_TICK, numberColor=GAUGE_VEGLIA_NUMBER, fontFamily="Bahnschrift", thinTicks=True,
        needleColor=GAUGE_VEGLIA_NEEDLE, needleTailColor=GAUGE_VEGLIA_TICK, needleLengthRatio=0.98,
        hubRingColor=GAUGE_VEGLIA_TICK, hubCapColor=GAUGE_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.30, labelFontRatio=0.075, numberFontRatio=0.12,
        # Same 270° sweep as classic, but rotated so 0 sits at 3 o'clock (gap moves to top-right).
        angleStart=0.0, angleSweep=270.0,
    ),
    "ferrari": AnalogGaugeSpec(
        bezelLight=GAUGE_BEZEL_OUTER, bezelDark=GAUGE_BEZEL_INNER, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_FERRARI_FACE, innerRingColor=None,
        tickColor=GAUGE_FERRARI_TICK, numberColor=GAUGE_FERRARI_NUMBER, fontFamily="Arial Black", thinTicks=False,
        needleColor=GAUGE_FERRARI_NEEDLE, needleTailColor=GAUGE_FERRARI_NEEDLE, needleLengthRatio=0.98,
        hubRingColor=GAUGE_HUB_RING, hubCapColor=GAUGE_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.20, labelFontRatio=0.07, numberFontRatio=0.12,
        # Wider sweep than classic, 0 sits exactly at 6 o'clock (dead-bottom).
        angleStart=90.0, angleSweep=280.0,
    ),
    "aston": AnalogGaugeSpec(
        bezelLight=GAUGE_ASTON_BEZEL_LIGHT, bezelDark=GAUGE_ASTON_BEZEL_DARK, bezelRings=14,
        faceRadiusRatio=0.95, faceColor=GAUGE_ASTON_FACE, innerRingColor=GAUGE_ASTON_BEZEL_DARK,
        tickColor=GAUGE_ASTON_TICK, numberColor=GAUGE_ASTON_NUMBER, fontFamily="Trebuchet MS", thinTicks=True,
        needleColor=GAUGE_ASTON_NEEDLE, needleTailColor=GAUGE_ASTON_NEEDLE, needleLengthRatio=0.98,
        hubRingColor=GAUGE_ASTON_BEZEL_LIGHT, hubCapColor="#1c1c1e",
        labelText="X1000", labelYRatio=0.28, labelFontRatio=0.065, numberFontRatio=0.12,
        # Reference dial sweeps counter-clockwise (numbers increase to the left of the gap).
        angleStart=135.0, angleSweep=-270.0,
    ),
    "american": AnalogGaugeSpec(
        bezelLight=GAUGE_AMERICAN_BEZEL_LIGHT, bezelDark=GAUGE_AMERICAN_BEZEL_DARK, bezelRings=14,
        faceRadiusRatio=0.88, faceColor=GAUGE_AMERICAN_FACE, innerRingColor=None,
        tickColor=GAUGE_AMERICAN_TICK, numberColor=GAUGE_AMERICAN_NUMBER, fontFamily="Segoe UI", thinTicks=True,
        needleColor=GAUGE_AMERICAN_NEEDLE, needleTailColor=GAUGE_AMERICAN_NEEDLE, needleLengthRatio=0.95,
        hubRingColor=GAUGE_AMERICAN_HUB, hubCapColor=GAUGE_AMERICAN_HUB,
        labelText="x 1000", labelYRatio=-0.45, labelFontRatio=0.06, numberFontRatio=0.12,
        angleStart=150.0, angleSweep=240.0,
        # D-shaped housing: flat at the bottom, just under the 0 and the top of the scale.
        zoneSector=(0.0, 0.8), readoutYRatio=-0.38, faceCut=0.58, needleStyle="slim",
    ),
    "amber": AnalogGaugeSpec(
        bezelLight=GAUGE_AMBER_BEZEL_LIGHT, bezelDark=GAUGE_AMBER_BEZEL_DARK, bezelRings=10,
        faceRadiusRatio=0.93, faceColor=GAUGE_AMBER_FACE, innerRingColor=None,
        tickColor=GAUGE_AMBER_TICK, numberColor=GAUGE_AMBER_NUMBER, fontFamily="Segoe UI Semibold", thinTicks=False,
        needleColor=GAUGE_AMBER_NEEDLE, needleTailColor=GAUGE_AMBER_NEEDLE, needleLengthRatio=0.95,
        hubRingColor=GAUGE_AMBER_HUB, hubCapColor=GAUGE_AMBER_NEEDLE,
        labelText=THOUSANDS_LABEL, labelYRatio=-0.38, labelFontRatio=0.07, numberFontRatio=0.12,
        angleStart=140.0, angleSweep=260.0,
        glowColor=GAUGE_AMBER_GLOW, glowRadiusRatio=0.95, readoutYRatio=-0.4,
    ),
    "german": AnalogGaugeSpec(
        bezelLight=GAUGE_GERMAN_BEZEL_LIGHT, bezelDark=GAUGE_GERMAN_BEZEL_DARK, bezelRings=10,
        faceRadiusRatio=0.84, faceColor=GAUGE_GERMAN_FACE, innerRingColor=None,
        tickColor=GAUGE_GERMAN_TICK, numberColor=GAUGE_GERMAN_NUMBER, fontFamily="Bahnschrift", thinTicks=True,
        needleColor=GAUGE_GERMAN_NEEDLE, needleTailColor=GAUGE_GERMAN_NEEDLE, needleLengthRatio=0.95,
        hubRingColor=GAUGE_GERMAN_HUB, hubCapColor=GAUGE_GERMAN_HUB,
        labelText=THOUSANDS_LABEL, labelYRatio=0.14, labelFontRatio=0.06, numberFontRatio=0.14,
        angleStart=145.0, angleSweep=250.0,
        readoutYRatio=0.62, needleStyle="slim",
    ),
}
