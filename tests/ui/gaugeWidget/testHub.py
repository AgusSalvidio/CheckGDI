import unittest
from dataclasses import replace

from src.ui.gauges.analogSpecs import ANALOG_GAUGE_SPECS
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

RING, CAP, DIAL = "#111111", "#cccccc", "#abcdef"
SIZE = 400
FACE = SIZE * 0.47 * ANALOG_GAUGE_SPECS["classic"].faceRadiusRatio


def drawn(**specChanges):
    spec = replace(ANALOG_GAUGE_SPECS["classic"], **specChanges)
    design = designTestResource.designWith(hubRingColor=RING, hubCapColor=CAP, dialColor=DIAL)
    return gaugeDrawingTestResource.drawnGaugeOfSpec(spec, design, size=SIZE)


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



if __name__ == "__main__":
    unittest.main()
