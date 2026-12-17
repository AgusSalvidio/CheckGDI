import math
import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeStyles, gaugeWidget


def luminance(color):
    red, green, blue = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def specOf(key):
    return gaugeWidget.ANALOG_GAUGE_SPECS[key]


def drawnTexts(key, count=4321, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=key, **changes)
    gaugeWidget.draw(canvas, 360, 360, count, 10000, design)
    return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


class LabelAndReadoutTest(unittest.TestCase):
    """The label and the count must not read as one block: they sit on opposite sides of the hub."""

    def testTheyAreOnOppositeSidesOfTheHubInEveryAnalogStyle(self):
        for key, spec in gaugeWidget.ANALOG_GAUGE_SPECS.items():
            with self.subTest(style=key):
                labelAbove = spec.labelYRatio > 0
                readoutAbove = spec.readoutYRatio < 0
                self.assertNotEqual(labelAbove, readoutAbove)

    def testTheReadoutKeepsClearOfTheHub(self):
        for key, spec in gaugeWidget.ANALOG_GAUGE_SPECS.items():
            with self.subTest(style=key):
                self.assertGreaterEqual(abs(spec.readoutYRatio), 0.2)


class CutDialsTest(unittest.TestCase):
    """A dial cut flat at the bottom keeps everything it shows above the cut."""

    def cutSpecs(self):
        return {key: spec for key, spec in gaugeWidget.ANALOG_GAUGE_SPECS.items() if spec.faceCut is not None}

    def testTheScaleEndsAboveTheCut(self):
        for key, spec in self.cutSpecs().items():
            with self.subTest(style=key):
                for angle in (spec.angleStart, spec.angleStart + spec.angleSweep):
                    self.assertLess(math.sin(math.radians(angle)), spec.faceCut)

    def testTheLabelAndTheReadoutStayAboveTheCut(self):
        for key, spec in self.cutSpecs().items():
            with self.subTest(style=key):
                self.assertLess(-spec.labelYRatio, spec.faceCut - 0.05)
                self.assertLess(spec.readoutYRatio, spec.faceCut - 0.05)


class CommonShapeTest(unittest.TestCase):
    """What every style copied from a reference photo must satisfy."""

    STYLES = ("compact", "american", "amber", "german")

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

    def testTheNumbersAndTheNeedleStandOutFromTheFace(self):
        for key in self.STYLES:
            with self.subTest(style=key):
                spec = specOf(key)
                self.assertGreater(abs(luminance(spec.faceColor) - luminance(spec.numberColor)), 0.5)
                self.assertGreater(abs(luminance(spec.faceColor) - luminance(spec.needleColor)), 0.25)

    def testTheFaceFitsInsideTheBezel(self):
        for key in self.STYLES:
            with self.subTest(style=key):
                self.assertTrue(0.7 <= specOf(key).faceRadiusRatio <= 0.95)


class CompactTest(unittest.TestCase):
    def testItHasAGlowAndACutFace(self):
        spec = specOf("compact")

        self.assertIsNotNone(spec.glowColor)
        self.assertIsNotNone(spec.faceCut)

    def testTheRedZoneIsABarOnTheRimInsteadOfTintedTicks(self):
        inner, outer = specOf("compact").zoneSector

        self.assertGreater(inner, 0.85)
        self.assertLessEqual(outer, 1.0)

    def testItsMajorTicksAreWhiteOverARingOfRedOnes(self):
        spec = specOf("compact")

        self.assertGreater(luminance(spec.majorTickColor), 0.8)
        self.assertGreater(int(spec.tickColor[1:3], 16), 180)
        self.assertLess(int(spec.tickColor[3:5], 16), 80)

    def testItHasABigDomedHub(self):
        spec = specOf("compact")

        self.assertEqual("dome", spec.hubStyle)
        self.assertGreaterEqual(spec.hubRadiusRatio, 0.15)
        self.assertLess(luminance(spec.hubRingColor), 0.1)

    def testTheLabelSitsHighAndTheGlowCloseToTheHub(self):
        spec = specOf("compact")

        self.assertGreaterEqual(spec.labelYRatio, 0.55)
        self.assertLessEqual(spec.glowRadiusRatio, 0.6)

    def testItIsLabelledLikeTheReference(self):
        self.assertIn("x1000", drawnTexts("compact"))

    def testTheReadoutFitsInTheFaceAboveTheCut(self):
        spec = specOf("compact")

        self.assertLess(spec.readoutYRatio, spec.faceCut)
        self.assertIn("4321", drawnTexts("compact"))


class AmericanTest(unittest.TestCase):
    def testItFillsTheDangerZoneAsASectorAndHasNoGlow(self):
        spec = specOf("american")

        self.assertIsNotNone(spec.zoneSector)
        self.assertIsNone(spec.glowColor)

    def testItIsShapedLikeADWithAFlatBottom(self):
        self.assertIsNotNone(specOf("american").faceCut)

    def testTheSectorIsAWedgeFromTheHubThatStaysInsideTheNumbers(self):
        inner, outer = specOf("american").zoneSector

        self.assertEqual(0.0, inner)
        self.assertTrue(0.6 <= outer <= 0.85)

    def testItIsLabelledLikeTheReferenceUnderTheHub(self):
        spec = specOf("american")

        self.assertIn("x 1000", drawnTexts("american"))
        self.assertLess(spec.labelYRatio, 0)


class AmberTest(unittest.TestCase):
    def testItIsALightFaceWithDarkNumbersAndAWarmGlowOverTheWholeFace(self):
        spec = specOf("amber")

        self.assertGreater(luminance(spec.faceColor), 0.6)
        self.assertLess(luminance(spec.numberColor), 0.2)
        self.assertIsNotNone(spec.glowColor)
        self.assertGreaterEqual(spec.glowRadiusRatio, 0.9)
        self.assertIsNone(spec.zoneSector)
        self.assertIsNone(spec.faceCut)

    def testItIsLabelledLikeTheReferenceUnderTheHub(self):
        self.assertIn("x1000", drawnTexts("amber"))
        self.assertLess(specOf("amber").labelYRatio, 0)


class GermanTest(unittest.TestCase):
    def testItIsAPlainBlackDialWithAThickBezelAndNoExtras(self):
        spec = specOf("german")

        self.assertLess(luminance(spec.faceColor), 0.1)
        self.assertLessEqual(spec.faceRadiusRatio, 0.88)
        self.assertIsNone(spec.glowColor)
        self.assertIsNone(spec.zoneSector)
        self.assertIsNone(spec.faceCut)

    def testItHasAnOrangeNeedleAndTheLabelAboveTheHub(self):
        spec = specOf("german")

        self.assertGreater(int(spec.needleColor[1:3], 16), 200)
        self.assertLess(int(spec.needleColor[5:7], 16), 80)
        self.assertGreater(spec.labelYRatio, 0)
        self.assertIn("x1000", drawnTexts("german"))


if __name__ == "__main__":
    unittest.main()
