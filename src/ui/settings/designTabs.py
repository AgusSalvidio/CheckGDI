"""The tabs that edit the design of a window: every one of them is in the dialog of a separate window too."""

from src.ui import gaugeStyles, needleStyles
from src.ui.settings.settingsTab import SettingsTab
from src.ui.widgets import addCheckRow, addColorPickerRow, addDropdown, addNumberRow, addSliderRow, addTextRow


class DesignTab(SettingsTab):
    label = "Design"
    gaugeOnly = True

    def build(self, parent):
        self._addTitle(parent, "Tachometer design")
        addDropdown(parent, self._designValue("gaugeStyle"), gaugeStyles.choices(), self._pickStyle)
        self._addColorRows(parent, ("Dial", "dialColor"), ("Numbers", "numberColor"))
        self._addFontRow(parent, "Font", "fontFamily")
        self._addColorRows(
            parent, ("Ticks", "tickColor"), ("Major ticks", "majorTickColor"), ("Bezel light", "bezelLightColor"),
            ("Bezel dark", "bezelDarkColor"), ("Inner ring", "innerRingColor"), ("Glow", "glowColor"),
        )

    def _pickStyle(self, style: str) -> None:
        self._setDesignValue("gaugeStyle", style)
        # The "auto" swatches show the style's own colors, so they have to be redrawn.
        self._reopen()


class NeedleTab(SettingsTab):
    label = "Needle"
    gaugeOnly = True

    def build(self, parent):
        self._addTitle(parent, "Needle")
        addDropdown(parent, self._designValue("needleStyle"), needleStyles.choices(), self._pickNeedle)
        self._addColorRows(
            parent, ("Color", "needleColor"), ("Tail", "needleTailColor"), ("Hub ring", "hubRingColor"),
            ("Hub cap", "hubCapColor"),
        )
        addSliderRow(
            parent, "Thickness", lambda: self._designValue("needleThickness"),
            lambda thickness: self._setDesignValue("needleThickness", thickness), self._onChange,
        )

    def _pickNeedle(self, needle: str) -> None:
        self._setDesignValue("needleStyle", needle)
        self._onChange()


class ZonesTab(SettingsTab):
    label = "Zones"
    gaugeOnly = True

    def build(self, parent):
        self._addTitle(parent, "Color zones")
        modes = (("multicolor", "Multicolor"), ("mono", "Mono"))
        addDropdown(parent, self._designValue("zoneMode"), modes, self._pickMode)
        self._addColorRows(parent, ("Mono accent", "accentColor"))
        for title, field in (("Yellow from", "warnThreshold"), ("Red from", "criticalThreshold")):
            addNumberRow(
                parent, title, lambda f=field: self._zoneValue(f), lambda value, f=field: self._setZoneValue(f, value),
                self._onChange, 0, self._context.gdiMax(),
            )
        for title, field in (("Safe zone", "safeColor"), ("Yellow zone", "warnColor"), ("Red zone", "criticalColor")):
            addColorPickerRow(
                parent, title, lambda f=field: self._zoneValue(f), lambda color, f=field: self._setZoneColor(f, color),
                self._onChange,
            )

    def _pickMode(self, mode: str) -> None:
        self._setDesignValue("zoneMode", mode)
        self._onChange()

    def _zoneValue(self, field: str):
        return getattr(self._designValue("zones"), field)

    def _setZoneValue(self, field: str, value) -> None:
        self._setDesignValue("zones", self._designValue("zones").replacing(**{field: value}))

    def _setZoneColor(self, field: str, color: str) -> None:
        """The zones have no "auto": it means the color they start with."""
        self._setZoneValue(field, getattr(self._context.defaultZones(), field) if color == "auto" else color)


class ScaleTab(SettingsTab):
    label = "Scale & text"
    gaugeOnly = True

    def build(self, parent):
        self._addTitle(parent, "Scale & text")
        addTextRow(parent, "Label text", self._labelText, self._setLabelText, self._onChange)
        self._addFontRow(parent, "Label font", "labelFontFamily")
        self._addColorRows(parent, ("Label color", "labelColor"), ("Readout box", "readoutBoxColor"))
        for title, field in (
            ("Show ticks", "showTicks"), ("Show numbers", "showNumbers"),
            ("Show label", "showLabel"), ("Show readout", "showReadout"),
            ("Show zone sector", "showZoneSector"), ("Show glow", "showGlow"),
        ):
            addCheckRow(
                parent, title, lambda f=field: self._designValue(f),
                lambda shown, f=field: self._setDesignValue(f, shown), self._onChange,
            )

    def _labelText(self) -> str:
        """The label as it is typed: on one line, with "\\n" for a line break, and empty for the style's own."""
        text = self._designValue("labelText")
        return "" if text == "auto" else text.replace("\n", "\\n")

    def _setLabelText(self, typed: str) -> None:
        self._setDesignValue("labelText", typed.strip().replace("\\n", "\n") or "auto")


class BarsTab(SettingsTab):
    label = "Bars & LEDs"
    gaugeOnly = True

    def build(self, parent):
        self._addTitle(parent, "Bars, LEDs and ring")
        self._addColorRows(
            parent, ("Lit segment", "litColor"), ("Unlit / track", "unlitColor"), ("LED on", "ledOnColor"),
            ("LED off", "ledOffColor"), ("Gradient low", "gradientLowColor"),
            ("Gradient mid", "gradientMidColor"), ("Gradient high", "gradientHighColor"),
        )


class CardsTab(SettingsTab):
    label = "Cards"

    def build(self, parent):
        self._addTitle(parent, "Cards and bars")
        self._addColorRows(
            parent, ("Background", "cardColor"), ("Text", "cardTextColor"), ("Muted text", "cardMutedColor"),
            ("Bar track", "barTrackColor"), ("Percentage", "percentageColor"),
            ("Pct. shadow", "percentageShadowColor"),
        )
        self._addFontRow(parent, "Font", "cardFontFamily")
