import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.ui import gaugeWidget

GDI_MAX = 10000


def scaleNumbers(gaugeStyle, majorSteps, gdiMax=GDI_MAX):
    """The texts the gauge draws when only its scale numbers are shown."""
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(
        gaugeStyle=gaugeStyle, majorSteps=majorSteps, showLabel=False, showReadout=False,
    )
    gaugeWidget.draw(canvas, 400, 400, 0, gdiMax, design)
    return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


class ScaleNumbersTest(unittest.TestCase):
    def testWholeThousandsShowNoDecimals(self):
        for style in ("classic", "jdm"):
            with self.subTest(style=style):
                self.assertEqual([str(n) for n in range(11)], scaleNumbers(style, 10))
                self.assertEqual(["0", "2", "4", "6", "8", "10"], scaleNumbers(style, 5))

    def testStepsThatSplitAThousandShowOneDecimal(self):
        for style in ("classic", "jdm"):
            with self.subTest(style=style):
                self.assertEqual(["0", "3.3", "6.7", "10"], scaleNumbers(style, 3))
                self.assertEqual(["0", "1.4", "2.9", "4.3", "5.7", "7.1", "8.6", "10"], scaleNumbers(style, 7))

    def testEveryNumberIsTheOneAtItsPosition(self):
        numbers = scaleNumbers("classic", 20)

        self.assertEqual([f"{n / 2:g}" for n in range(21)], numbers)
        self.assertEqual(len(numbers), len(set(numbers)))

    def testTheJdmDefaultStepsShowWhereEachMarkReallyIs(self):
        self.assertEqual(
            ["0", "1.1", "2.2", "3.3", "4.4", "5.6", "6.7", "7.8", "8.9", "10"], scaleNumbers("jdm", 0),
        )


if __name__ == "__main__":
    unittest.main()
