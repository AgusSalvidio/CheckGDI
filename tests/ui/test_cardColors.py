import unittest

from src.config.configManager import ConfigManager
from src.ui import cards
from src.ui.palette import BG_CARD, FG_HEADER, FG_MUTED, BAR_BG
from tests.testResources.designTestResource import designTestResource
from tests.testResources.gaugeDrawingTestResource import gaugeDrawingTestResource

FILL = "#00aa00"


def drawnBar(showPercentage=True, **changes):
    canvas = gaugeDrawingTestResource.canvas()
    canvas.winfo_width.return_value = 200
    canvas.winfo_height.return_value = 16
    cards.drawBar(canvas, 0.5, FILL, showPercentage, cards.CardColors.of(designTestResource.designWith(**changes)))
    return canvas


def fills(canvas):
    return [call.kwargs["fill"] for call in canvas.create_rectangle.call_args_list]


def textColors(canvas):
    return [call.kwargs["fill"] for call in canvas.create_text.call_args_list]


class CardColorsTest(unittest.TestCase):
    def testTheCardKeepsTheCurrentLookByDefault(self):
        colors = cards.CardColors.of(designTestResource.defaultDesign())

        self.assertEqual((BG_CARD, FG_HEADER, FG_MUTED, BAR_BG), (colors.card, colors.text, colors.muted, colors.track))
        self.assertEqual("Consolas", colors.font)

    def testEveryColorAndTheFontCanBeChanged(self):
        colors = cards.CardColors.of(designTestResource.designWith(
            cardColor="#010101", cardTextColor="#020202", cardMutedColor="#030303", barTrackColor="#040404",
            cardFontFamily="Impact",
        ))

        self.assertEqual(
            ("#010101", "#020202", "#030303", "#040404", "Impact"),
            (colors.card, colors.text, colors.muted, colors.track, colors.font),
        )


class BarTest(unittest.TestCase):
    def testTheBarDrawsItsTrackAndThenTheFill(self):
        self.assertEqual([BAR_BG, FILL], fills(drawnBar()))

    def testTheTrackUsesTheColorOfTheDesign(self):
        self.assertEqual(["#040404", FILL], fills(drawnBar(barTrackColor="#040404")))

    def testThePercentageUsesItsOwnColors(self):
        self.assertEqual(["#1e1e2e", "#cdd6f4"], textColors(drawnBar()))
        self.assertEqual(["#050505", "#060606"], textColors(drawnBar(
            percentageShadowColor="#050505", percentageColor="#060606",
        )))

    def testNoPercentageWhenItIsOff(self):
        self.assertEqual([], textColors(drawnBar(showPercentage=False)))


class EnvironmentTest(unittest.TestCase):
    def testTheEnvironmentSetsTheCardColors(self):
        loaded = ConfigManager(environment={"GAUGE_CARD_COLOR": "#ABCDEF", "GAUGE_CARD_FONT_FAMILY": "Impact"}).gaugeDesign()

        self.assertEqual("#abcdef", loaded.cardColor)
        self.assertEqual("impact", loaded.cardFontFamily)
        self.assertEqual("auto", loaded.barTrackColor)


if __name__ == "__main__":
    unittest.main()
