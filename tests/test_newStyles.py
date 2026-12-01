import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeStyles, gaugeWidget


def specOf(key):
    return gaugeWidget.ANALOG_GAUGE_SPECS[key]


def drawnTexts(key, count=4321, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=key, **changes)
    gaugeWidget.draw(canvas, 360, 360, count, 10000, design)
    return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


class CommonShapeTest(unittest.TestCase):
    """What every style copied from a reference photo must satisfy."""

    STYLES = ("compact",)

    def testTheStyleIsListedAsAnAnalogDial(self):
        for key in self.STYLES:
            with self.subTest(style=key):
                self.assertIn(key, [k for k, _ in gaugeStyles.choices()])
                self.assertTrue(gaugeStyles.isAnalog(key))
                self.assertFalse(gaugeStyles.isRectangular(key))

    def testTheScaleIsCenteredOnTheTopAndSweepsLessThanAFullTurn(self):
        for key in self.STYLES:
            with self.subTest(style=key):
                spec = specOf(key)
                self.assertAlmostEqual(270, (spec.angleStart + spec.angleSweep / 2) % 360, delta=1)
                self.assertGreater(spec.angleSweep, 180)
                self.assertLess(spec.angleSweep, 300)

    def testTheFaceFitsInsideTheBezel(self):
        for key in self.STYLES:
            with self.subTest(style=key):
                self.assertTrue(0.7 <= specOf(key).faceRadiusRatio <= 0.95)


class CompactTest(unittest.TestCase):
    def testItHasAGlowAndACutFaceButNoSector(self):
        spec = specOf("compact")

        self.assertIsNotNone(spec.glowColor)
        self.assertIsNotNone(spec.faceCut)
        self.assertIsNone(spec.zoneSector)

    def testItIsLabelledLikeTheReference(self):
        self.assertIn("x1000 r/min", drawnTexts("compact"))

    def testTheReadoutFitsInTheFaceAboveTheCut(self):
        spec = specOf("compact")

        self.assertLess(spec.readoutYRatio, spec.faceCut)
        self.assertIn("4321", drawnTexts("compact"))


if __name__ == "__main__":
    unittest.main()
