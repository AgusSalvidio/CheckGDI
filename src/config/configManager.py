import os
from dotenv import load_dotenv

from src.core.gaugeDesign import GaugeDesign, clampedMajorSteps, NEEDLE_THICKNESS_MIN, NEEDLE_THICKNESS_MAX
from src.core.zones import Zones

SWITCH_KEYS = {
    "showTicks": "GAUGE_SHOW_TICKS",
    "showNumbers": "GAUGE_SHOW_NUMBERS",
    "showLabel": "GAUGE_SHOW_LABEL",
    "showReadout": "GAUGE_SHOW_READOUT",
    "showZoneSector": "GAUGE_SHOW_ZONE_SECTOR",
    "showGlow": "GAUGE_SHOW_GLOW",
}

# Design values that are "auto" (the gauge style's own) unless the environment sets them.
AUTO_DESIGN_KEYS = {
    "bezelLightColor": "GAUGE_BEZEL_LIGHT_COLOR",
    "bezelDarkColor": "GAUGE_BEZEL_DARK_COLOR",
    "tickColor": "GAUGE_TICK_COLOR",
    "majorTickColor": "GAUGE_MAJOR_TICK_COLOR",
    "hubRingColor": "GAUGE_HUB_RING_COLOR",
    "hubCapColor": "GAUGE_HUB_CAP_COLOR",
    "needleTailColor": "GAUGE_NEEDLE_TAIL_COLOR",
    "innerRingColor": "GAUGE_INNER_RING_COLOR",
    "labelColor": "GAUGE_LABEL_COLOR",
    "litColor": "GAUGE_LIT_COLOR",
    "unlitColor": "GAUGE_UNLIT_COLOR",
    "ledOnColor": "GAUGE_LED_ON_COLOR",
    "ledOffColor": "GAUGE_LED_OFF_COLOR",
    "gradientLowColor": "GAUGE_GRADIENT_LOW_COLOR",
    "gradientMidColor": "GAUGE_GRADIENT_MID_COLOR",
    "gradientHighColor": "GAUGE_GRADIENT_HIGH_COLOR",
    "glowColor": "GAUGE_GLOW_COLOR",
    "labelFontFamily": "GAUGE_LABEL_FONT_FAMILY",
    "cardColor": "GAUGE_CARD_COLOR",
    "cardTextColor": "GAUGE_CARD_TEXT_COLOR",
    "cardMutedColor": "GAUGE_CARD_MUTED_COLOR",
    "cardFontFamily": "GAUGE_CARD_FONT_FAMILY",
    "barTrackColor": "GAUGE_BAR_TRACK_COLOR",
    "percentageColor": "GAUGE_PERCENTAGE_COLOR",
    "percentageShadowColor": "GAUGE_PERCENTAGE_SHADOW_COLOR",
}


class ConfigManager:
    def __init__(self, environment=None):
        if environment is None:
            load_dotenv()
            environment = os.environ
        self._environment = environment

    # ── Generic env-parsing helpers ─────────────────────────────────────────────

    def _str(self, key: str, default: str) -> str:
        return self._environment.get(key, default).strip().lower()

    def _int(self, key: str, default: int) -> int:
        return int(self._environment.get(key, str(default)))

    def _bool(self, key: str, default: bool) -> bool:
        return self._environment.get(key, str(default)).strip().lower() == "true"

    def _float(self, key: str, default: float, lo: float, hi: float) -> float:
        try:
            value = float(self._environment.get(key, str(default)).strip())
        except ValueError:
            value = default
        return max(lo, min(value, hi))

    # ── Processes ─────────────────────────────────────────────────────────────

    def processNames(self) -> list[str]:
        raw = self._environment.get("PROCESS_NAMES", "abt")
        return [name.strip() for name in raw.split(",") if name.strip()]

    # ── Polling / thresholds ─────────────────────────────────────────────────

    def pollInterval(self) -> int:
        return self._int("POLL_INTERVAL", 10)

    def gdiWarnThreshold(self) -> int:
        return self._int("GDI_WARN_THRESHOLD", 100)

    def gdiCriticalThreshold(self) -> int:
        return self._int("GDI_CRITICAL_THRESHOLD", 300)

    def gdiMax(self) -> int:
        return self._int("GDI_MAX", 10000)

    def zones(self) -> Zones:
        warn, critical = sorted((self.gdiWarnThreshold(), self.gdiCriticalThreshold()))
        return Zones(
            warn, critical,
            self._str("GAUGE_ZONE_SAFE_COLOR", "#22c55e"),
            self._str("GAUGE_ZONE_WARN_COLOR", "#eab308"),
            self._str("GAUGE_ZONE_CRITICAL_COLOR", "#dc2626"),
        )

    # ── Notifications ────────────────────────────────────────────────────────

    def notificationEnabled(self) -> bool:
        return self._bool("NOTIFICATION_ENABLED", True)

    def notificationCooldown(self) -> int:
        return self._int("NOTIFICATION_COOLDOWN", 60)

    # ── Display ───────────────────────────────────────────────────────────────

    def showBar(self) -> bool:
        return self._bool("SHOW_BAR", True)

    def showPercentage(self) -> bool:
        return self._bool("SHOW_PERCENTAGE", True)

    def viewStyle(self) -> str:
        return self._str("VIEW_STYLE", "bars")

    def gaugeStyle(self) -> str:
        return self._str("GAUGE_STYLE", "classic")

    def needleStyle(self) -> str:
        return self._str("NEEDLE_STYLE", "classic")

    def needleColor(self) -> str:
        return self._str("NEEDLE_COLOR", "auto")

    def zoneMode(self) -> str:
        return self._str("GAUGE_ZONE_MODE", "multicolor")

    def accentColor(self) -> str:
        return self._str("GAUGE_ACCENT_COLOR", "auto")

    def numberColor(self) -> str:
        return self._str("GAUGE_NUMBER_COLOR", "auto")

    def dialColor(self) -> str:
        return self._str("GAUGE_DIAL_COLOR", "auto")

    def fontFamily(self) -> str:
        return self._str("GAUGE_FONT_FAMILY", "auto")

    def needleThickness(self) -> float:
        return self._float("NEEDLE_THICKNESS", 1.0, NEEDLE_THICKNESS_MIN, NEEDLE_THICKNESS_MAX)

    def majorSteps(self) -> int:
        """Number of major divisions of the scale; 0 keeps the style's own."""
        try:
            steps = int(self._environment.get("GAUGE_MAJOR_STEPS", "0").strip())
        except ValueError:
            return 0
        return clampedMajorSteps(steps)

    def gaugeDesign(self) -> GaugeDesign:
        return GaugeDesign(
            gaugeStyle=self.gaugeStyle(), needleStyle=self.needleStyle(), needleColor=self.needleColor(),
            zoneMode=self.zoneMode(), accentColor=self.accentColor(), numberColor=self.numberColor(),
            dialColor=self.dialColor(), needleThickness=self.needleThickness(), fontFamily=self.fontFamily(),
            zones=self.zones(),
            labelText=self._environment.get("GAUGE_LABEL_TEXT", "auto").strip().replace("\\n", "\n"),
            majorSteps=self.majorSteps(),
            **{switch: self._bool(key, True) for switch, key in SWITCH_KEYS.items()},
            **{field: self._str(key, "auto") for field, key in AUTO_DESIGN_KEYS.items()},
        )
