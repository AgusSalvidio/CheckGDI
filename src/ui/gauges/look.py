from src.core.gaugeDesign import GaugeDesign

# The color each of these takes while neither the design nor the style has one for it.
_FOLLOWS = {"accentColor": "needleColor", "majorTickColor": "tickColor", "labelColor": "numberColor"}


class Look:
    """A design as one gauge style shows it: whatever the design leaves as "auto" is the style's own. The single
    place that decides it, for the drawing and for the swatches of the settings dialog."""

    def __init__(self, design: GaugeDesign, style) -> None:
        self.design = design
        self._style = style

    def color(self, field: str) -> str:
        return self.optionalColor(field) or self.color(_FOLLOWS.get(field, "tickColor"))

    def optionalColor(self, field: str) -> str | None:
        """None when neither the design nor the style has that color, for the parts that are then not drawn."""
        return self.design.orDefault(field, self._style.defaultColor(field))

    def font(self) -> str:
        return self.design.orDefault("fontFamily", self._style.fontFamily)

    def labelFont(self) -> str:
        return self.design.orDefault("labelFontFamily", self.font())

    def isMono(self) -> bool:
        return self.design.zoneMode == "mono"

    def zoneColor(self, value: float, safeColor: str | None = None) -> str:
        """The color of the zone the value is in, or the accent for every value in mono mode."""
        return self.color("accentColor") if self.isMono() else self.design.zones.colorFor(value, safeColor)

    def readoutBoxColor(self, count: float) -> str:
        """The box behind the count, in the styles that have one: the color of its zone unless the design picks one."""
        return self.design.orDefault("readoutBoxColor", self.zoneColor(count))
