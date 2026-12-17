import unittest
from dataclasses import replace
from unittest.mock import MagicMock, patch

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget

RING, CAP, DIAL = "#111111", "#cccccc", "#abcdef"
SIZE = 400
FACE = SIZE * 0.47 * gaugeWidget.ANALOG_GAUGE_SPECS["classic"].faceRadiusRatio


def drawn(**specChanges):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    spec = replace(gaugeWidget.ANALOG_GAUGE_SPECS["classic"], **specChanges)
    design = ConfigManager(environment={}).gaugeDesign().replacing(
        gaugeStyle="hubtest", hubRingColor=RING, hubCapColor=CAP, dialColor=DIAL,
    )
    with patch.dict(gaugeWidget.ANALOG_GAUGE_SPECS, {"hubtest": spec}):
        gaugeWidget.draw(canvas, SIZE, SIZE, 0, 10000, design)
    return canvas


def ringWidth(canvas):
    ring = next(call.args for call in canvas.create_oval.call_args_list if call.kwargs.get("fill") == RING)
    return ring[2] - ring[0]


def discsInside(canvas, radius):
    return [call for call in canvas.create_oval.call_args_list if call.args[2] - call.args[0] < 2 * radius]


class HubTest(unittest.TestCase):
    def testTheHubIsATenthOfTheFaceByDefault(self):
        self.assertAlmostEqual(2 * FACE * 0.1, ringWidth(drawn()), places=3)

    def testAStyleCanAskForABiggerHub(self):
        self.assertAlmostEqual(2 * FACE * 0.2, ringWidth(drawn(hubRadiusRatio=0.2)), places=3)

    def testAScrewHubHasASlotAcrossItsCap(self):
        slots = [call for call in drawn().create_line.call_args_list if call.kwargs.get("fill") == DIAL]

        self.assertEqual(1, len(slots))

    def testADomedHubShadesItsCapAndHasNoSlot(self):
        canvas = drawn(hubStyle="dome", hubRadiusRatio=0.2)
        slots = [call for call in canvas.create_line.call_args_list if call.kwargs.get("fill") == DIAL]

        self.assertEqual([], slots)
        self.assertGreater(len(discsInside(canvas, FACE * 0.2)), 3)
        self.assertIn(CAP, {call.kwargs.get("fill") for call in discsInside(canvas, FACE * 0.2)})


if __name__ == "__main__":
    unittest.main()
