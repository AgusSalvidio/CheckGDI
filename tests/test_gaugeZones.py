import unittest
from unittest.mock import MagicMock

from src.core.gaugeDesign import GaugeDesign
from src.core.zones import Zones
from src.ui import gaugeWidget

SAFE = "#00aa00"
WARN = "#aaaa00"
CRITICAL = "#aa0000"
ZONES = Zones(2000, 6000, SAFE, WARN, CRITICAL)


def drawnWith(gaugeStyle, count, zones=ZONES, zoneMode="multicolor"):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = GaugeDesign(
        gaugeStyle=gaugeStyle, needleStyle="classic", needleColor="auto", zoneMode=zoneMode,
        accentColor="auto", numberColor="auto", dialColor="auto", needleThickness=1.0,
        fontFamily="auto", zones=zones, bezelLightColor="auto", bezelDarkColor="auto", tickColor="auto",
    )
    gaugeWidget.draw(canvas, 400, 400, count, 10000, design)
    return canvas


def colorsUsed(canvas):
    return {call.kwargs.get("fill") or call.kwargs.get("outline") for call in canvas.method_calls}


class GaugeZonesTest(unittest.TestCase):
    def testAnalogTicksUseTheZoneColorsOfTheProfile(self):
        colors = colorsUsed(drawnWith("classic", 0))

        self.assertIn(WARN, colors)
        self.assertIn(CRITICAL, colors)

    def testAnalogTicksInMonoModeIgnoreTheZoneColors(self):
        colors = colorsUsed(drawnWith("classic", 0, zoneMode="mono"))

        self.assertNotIn(WARN, colors)
        self.assertNotIn(CRITICAL, colors)

    def testDigitalArcTakesTheColorOfTheZoneTheValueIsIn(self):
        self.assertIn(SAFE, colorsUsed(drawnWith("digital", 1000)))
        self.assertIn(WARN, colorsUsed(drawnWith("digital", 3000)))
        self.assertIn(CRITICAL, colorsUsed(drawnWith("digital", 9000)))

    def testJdmSegmentsUseTheZoneColors(self):
        colors = colorsUsed(drawnWith("jdm", 10000))

        self.assertIn(WARN, colors)
        self.assertIn(CRITICAL, colors)

    def testTelemetryDoesNotBreakWhenThresholdsAreTheSame(self):
        drawnWith("telemetry", 5000, zones=Zones(5000, 5000, SAFE, WARN, CRITICAL))


if __name__ == "__main__":
    unittest.main()
