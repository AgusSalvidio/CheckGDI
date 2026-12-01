from src.core.gaugeDesign import NEEDLE_THICKNESS_MIN, NEEDLE_THICKNESS_MAX
from src.core.zones import Zones


class DesignAccess:
    """Reads and changes single values of a gauge design. Whatever holds a design (the active profile,
    a detached window) gets these by providing `design()` and `setDesign()`."""

    def gaugeStyle(self) -> str:
        return self.design().gaugeStyle

    def setGaugeStyle(self, gaugeStyle: str) -> None:
        self._setField("gaugeStyle", gaugeStyle)

    def needleStyle(self) -> str:
        return self.design().needleStyle

    def setNeedleStyle(self, needleStyle: str) -> None:
        self._setField("needleStyle", needleStyle)

    def needleColor(self) -> str:
        return self.design().needleColor

    def setNeedleColor(self, needleColor: str) -> None:
        self._setField("needleColor", needleColor)

    def zoneMode(self) -> str:
        return self.design().zoneMode

    def setZoneMode(self, zoneMode: str) -> None:
        self._setField("zoneMode", zoneMode)

    def accentColor(self) -> str:
        return self.design().accentColor

    def setAccentColor(self, accentColor: str) -> None:
        self._setField("accentColor", accentColor)

    def numberColor(self) -> str:
        return self.design().numberColor

    def setNumberColor(self, numberColor: str) -> None:
        self._setField("numberColor", numberColor)

    def dialColor(self) -> str:
        return self.design().dialColor

    def setDialColor(self, dialColor: str) -> None:
        self._setField("dialColor", dialColor)

    def fontFamily(self) -> str:
        return self.design().fontFamily

    def setFontFamily(self, fontFamily: str) -> None:
        self._setField("fontFamily", fontFamily)

    def needleThickness(self) -> float:
        return self.design().needleThickness

    def setNeedleThickness(self, needleThickness: float) -> None:
        clamped = max(NEEDLE_THICKNESS_MIN, min(float(needleThickness), NEEDLE_THICKNESS_MAX))
        self._setField("needleThickness", clamped)

    def zones(self) -> Zones:
        return self.design().zones

    def setZones(self, zones: Zones) -> None:
        self._setField("zones", zones)

    def _setField(self, name: str, value) -> None:
        self.setDesign(self.design().replacing(**{name: value}))
