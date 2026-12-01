import unittest
from dataclasses import replace
from unittest.mock import MagicMock, patch

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget

BEZEL_DARK = "#abcdef"
SIZE = 400


def drawn(faceCut, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    spec = replace(gaugeWidget.ANALOG_GAUGE_SPECS["classic"], faceCut=faceCut)
    values = {"gaugeStyle": "cuttest", "bezelDarkColor": BEZEL_DARK, **changes}
    design = ConfigManager(environment={}).gaugeDesign().replacing(**values)
    with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {"cuttest": spec}):
        gaugeWidget.draw(canvas, SIZE, SIZE, 0, 10000, design)
    return canvas


def cutPolygons(canvas, color=BEZEL_DARK):
    return [call.args for call in canvas.create_polygon.call_args_list if call.kwargs["fill"] == color]


class FaceCutTest(unittest.TestCase):
    def testAStyleWithoutACutKeepsTheWholeFace(self):
        self.assertEqual([], cutPolygons(drawn(None)))

    def testTheLowerPartOfTheFaceTakesTheBezelColor(self):
        polygons = cutPolygons(drawn(0.35))

        self.assertEqual(1, len(polygons))

    def testTheCutIsAStraightChordBelowTheCenterThatEndsAtTheFaceEdge(self):
        faceRadius = SIZE * 0.47 * 0.95
        center = SIZE / 2
        points = cutPolygons(drawn(0.35))[0]
        xs, ys = points[0::2], points[1::2]

        self.assertAlmostEqual(center + 0.35 * faceRadius, min(ys), places=3)
        self.assertAlmostEqual(center + faceRadius, max(ys), places=3)
        self.assertLess(max(xs) - min(xs), 2 * faceRadius)
        self.assertAlmostEqual(center, (max(xs) + min(xs)) / 2, places=3)

    def testADeeperCutHidesMore(self):
        shallow = cutPolygons(drawn(0.6))[0]
        deep = cutPolygons(drawn(0.1))[0]

        self.assertLess(min(deep[1::2]), min(shallow[1::2]))

    def testTheCutUsesTheDarkBezelToneOfTheDesign(self):
        self.assertEqual(1, len(cutPolygons(drawn(0.35, bezelDarkColor="#112233"), color="#112233")))


if __name__ == "__main__":
    unittest.main()
