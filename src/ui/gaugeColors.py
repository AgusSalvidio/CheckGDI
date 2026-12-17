"""Resolves the effective color to draw with when a setting is "auto" — a single source of
truth shared by the gauge card (for actual drawing) and the settings dialog (for swatch
previews), instead of duplicating each gauge style's default colors in multiple places."""

from src.ui import cards, gaugeWidget

# The bar card colors are not per gauge style: their defaults live in CardColors.
_CARD_COLOR_ATTRIBUTES = {
    "cardColor": "card", "cardTextColor": "text", "cardMutedColor": "muted", "barTrackColor": "track",
    "percentageColor": "percentage", "percentageShadowColor": "percentageShadow",
}


def resolvedColor(context, field: str) -> str:
    design = context.design()
    if field in _CARD_COLOR_ATTRIBUTES:
        return getattr(cards.CardColors.of(design), _CARD_COLOR_ATTRIBUTES[field])
    color = getattr(design, field)
    if color != "auto":
        return color
    if field == "accentColor":
        return resolvedColor(context, "needleColor")
    if field == "majorTickColor":
        # A style without a color of its own for them draws its major ticks with the tick color.
        return gaugeWidget.ownMajorTickColor(design.gaugeStyle) or resolvedColor(context, "tickColor")
    return gaugeWidget.styleDefault(design.gaugeStyle, field)


def resolvedFontFamily(context, field: str = "fontFamily") -> str:
    """The font a design font field draws with; the label font follows the number font."""
    font = getattr(context.design(), field)
    if font != "auto":
        return font
    if field == "cardFontFamily":
        return cards.CardColors.of(context.design()).font
    if field == "labelFontFamily":
        return resolvedFontFamily(context)
    return gaugeWidget.defaultFontFamily(context.gaugeStyle())
