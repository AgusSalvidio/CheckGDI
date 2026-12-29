"""Resolves the effective color to draw with when a setting is "auto" — a single source of
truth shared by the gauge card (for actual drawing) and the settings dialog (for swatch
previews), instead of duplicating each gauge style's default colors in multiple places."""

from src.ui import cards, gaugeStyles

# The bar card colors are not per gauge style: their defaults live in CardColors.
_CARD_COLOR_ATTRIBUTES = {
    "cardColor": "card", "cardTextColor": "text", "cardMutedColor": "muted", "barTrackColor": "track",
    "percentageColor": "percentage", "percentageShadowColor": "percentageShadow",
}


def resolvedColor(context, field: str) -> str:
    design = context.design()
    if field in _CARD_COLOR_ATTRIBUTES:
        return getattr(cards.CardColors.of(design), _CARD_COLOR_ATTRIBUTES[field])
    return gaugeStyles.lookOf(design).color(field)
