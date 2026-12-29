import unittest
from unittest.mock import MagicMock

from src.config.configManager import ConfigManager
from src.core.gaugeDesign import GaugeDesign
from src.ui import gaugeWidget

CHOSEN = "#123456"
ALL_STYLES = ("classic", "retro", "veglia", "ferrari", "aston", "jdm", "telemetry", "digital")


def drawn(gaugeStyle="classic", count=1234, **changes):
    canvas = MagicMock()
    canvas.winfo_exists.return_value = True
    design = ConfigManager(environment={}).gaugeDesign().replacing(gaugeStyle=gaugeStyle, **changes)
    gaugeWidget.draw(canvas, 400, 400, count, 10000, design)
    return canvas


def texts(canvas):
    return [call.kwargs["text"] for call in canvas.create_text.call_args_list]


def scaleNumbers(canvas):
    """The scale numbers among the drawn texts: whole (5) or with one decimal (5.6), never the readout."""
    return [t for t in texts(canvas) if t.replace(".", "", 1).isdigit() and t != "1234"]


def fontOf(canvas, text):
    return next(call.kwargs["font"] for call in canvas.create_text.call_args_list if call.kwargs["text"] == text)


def colorsUsed(canvas):
    return {call.kwargs.get("fill") or call.kwargs.get("outline") for call in canvas.method_calls}


class FontsAndTextsTest(unittest.TestCase):
    def testTheLabelHasItsOwnFontAndTheNumbersKeepTheirs(self):
        canvas = drawn("classic", fontFamily="Consolas", labelFontFamily="Impact")

        self.assertEqual("Impact", fontOf(canvas, "x1000")[0])
        self.assertEqual("Consolas", fontOf(canvas, "1234")[0])

    def testTheLabelFollowsTheNumberFontByDefault(self):
        canvas = drawn("classic", fontFamily="Consolas")

        self.assertEqual("Consolas", fontOf(canvas, "x1000")[0])

    def testTheLabelTextCanBeReplacedInEveryStyle(self):
        for style in ALL_STYLES:
            with self.subTest(style=style):
                self.assertIn("MY TEXT", texts(drawn(style, labelText="MY TEXT")))

    def testTheStyleLabelIsUsedWhenTheTextIsAuto(self):
        self.assertIn("x1000", texts(drawn("classic")))
        self.assertIn("X1000", texts(drawn("aston")))


class ScaleStepsTest(unittest.TestCase):
    def testTheAnalogScaleHasTenStepsByDefault(self):
        numbers = [t for t in texts(drawn("classic")) if t.isdigit() and int(t) <= 10 and t != "1234"]

        self.assertEqual([str(n) for n in range(11)], numbers)

    def testTheAnalogScaleCanHaveFewerNumbers(self):
        numbers = [t for t in texts(drawn("classic", majorSteps=5)) if t.isdigit() and t != "1234"]

        self.assertEqual(["0", "2", "4", "6", "8", "10"], numbers)

    def testTheJdmScaleKeepsItsOwnDefaultAndCanBeChanged(self):
        default = scaleNumbers(drawn("jdm"))
        fewer = scaleNumbers(drawn("jdm", majorSteps=5))

        self.assertEqual(10, len(default))
        self.assertEqual(6, len(fewer))


class VisibilityTest(unittest.TestCase):
    def testNumbersCanBeHidden(self):
        for style in ("classic", "jdm"):
            with self.subTest(style=style):
                shown = texts(drawn(style))
                hidden = texts(drawn(style, showNumbers=False))

                self.assertIn("10", shown)
                self.assertNotIn("10", hidden)
                self.assertIn("1234", hidden)

    def testTheLabelCanBeHiddenInEveryStyle(self):
        for style in ALL_STYLES:
            with self.subTest(style=style):
                self.assertIn("MY TEXT", texts(drawn(style, labelText="MY TEXT")))
                self.assertNotIn("MY TEXT", texts(drawn(style, labelText="MY TEXT", showLabel=False)))

    def testTheReadoutCanBeHiddenInEveryStyle(self):
        for style in ALL_STYLES:
            with self.subTest(style=style):
                self.assertIn("1234", texts(drawn(style)))
                self.assertNotIn("1234", texts(drawn(style, showReadout=False)))

    def testTicksCanBeHidden(self):
        self.assertIn(CHOSEN, colorsUsed(drawn("classic", tickColor=CHOSEN)))
        self.assertNotIn(CHOSEN, colorsUsed(drawn("classic", tickColor=CHOSEN, showTicks=False)))

    def testTheDigitalReferenceTicksCanBeHidden(self):
        shown = drawn("digital").create_line.call_count
        hidden = drawn("digital", showTicks=False).create_line.call_count

        self.assertGreater(shown, hidden)


class SavedDesignTest(unittest.TestCase):
    def testStepsAndSwitchesComeBackWithTheirTypes(self):
        default = ConfigManager(environment={}).gaugeDesign()

        restored = GaugeDesign.fromDict({"majorSteps": "5", "showTicks": 0}, default)

        self.assertEqual(5, restored.majorSteps)
        self.assertIs(False, restored.showTicks)
        self.assertIs(True, restored.showNumbers)


class EnvironmentTest(unittest.TestCase):
    def testTheEnvironmentSetsFontsTextsStepsAndSwitches(self):
        design = ConfigManager(environment={
            "GAUGE_LABEL_FONT_FAMILY": "Impact", "GAUGE_LABEL_TEXT": "Handles\\nx1000", "GAUGE_MAJOR_STEPS": "8",
            "GAUGE_SHOW_TICKS": "false",
        }).gaugeDesign()

        self.assertEqual("impact", design.labelFontFamily)
        self.assertEqual("Handles\nx1000", design.labelText)
        self.assertEqual(8, design.majorSteps)
        self.assertIs(False, design.showTicks)
        self.assertIs(True, design.showLabel)

    def testTheDefaultsKeepTheCurrentLook(self):
        design = ConfigManager(environment={}).gaugeDesign()

        self.assertEqual(("auto", "auto", 0), (design.labelFontFamily, design.labelText, design.majorSteps))
        self.assertTrue(all((design.showTicks, design.showNumbers, design.showLabel, design.showReadout)))

    def testTheNumberOfStepsStaysInARangeThatCanBeDrawn(self):
        self.assertEqual(2, ConfigManager(environment={"GAUGE_MAJOR_STEPS": "1"}).gaugeDesign().majorSteps)
        self.assertEqual(20, ConfigManager(environment={"GAUGE_MAJOR_STEPS": "99"}).gaugeDesign().majorSteps)
        self.assertEqual(0, ConfigManager(environment={"GAUGE_MAJOR_STEPS": "0"}).gaugeDesign().majorSteps)
        self.assertEqual(0, ConfigManager(environment={"GAUGE_MAJOR_STEPS": "many"}).gaugeDesign().majorSteps)


if __name__ == "__main__":
    unittest.main()
