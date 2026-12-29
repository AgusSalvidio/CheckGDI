import unittest

from src.ui import needleStyles
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource


class NeedleStylesTest(unittest.TestCase):
    def testTheDialogOffersAutoFirstAndThenEveryNeedle(self):
        self.assertEqual(
            ["auto", "classic", "sport", "twin", "line", "slim", "tipped"], [key for key, _ in needleStyles.choices()],
        )

    def testEveryChoiceHasALabelForTheDialog(self):
        self.assertTrue(all(label for _, label in needleStyles.choices()))

    def testEveryNeedleHasADrawingOfItsOwn(self):
        keys = [key for key, _ in needleStyles.choices() if key != "auto"]
        drawings = [gaugeDrawingTestResource.needleDrawing("classic", key) for key in keys]

        for key, drawing in zip(keys, drawings):
            with self.subTest(needle=key):
                self.assertEqual(1, drawings.count(drawing))

    def testTheTippedNeedleTakesItsThreeColorsFromTheDesign(self):
        colors = {"needleColor": "#111111", "needleTailColor": "#222222", "accentColor": "#333333"}
        canvas = gaugeDrawingTestResource.drawnGauge(designTestResource.designWith(needleStyle="tipped", **colors))

        self.assertLessEqual(set(colors.values()), gaugeDrawingTestResource.colorsUsed(canvas))


if __name__ == "__main__":
    unittest.main()
