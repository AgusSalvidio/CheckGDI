from dataclasses import dataclass, fields, replace

from src.core.zones import Zones

NEEDLE_THICKNESS_MIN = 0.5
NEEDLE_THICKNESS_MAX = 3.0

# The design elements that can be shown or hidden.
SWITCHES = ("showTicks", "showNumbers", "showLabel", "showReadout", "showZoneSector", "showGlow")

MAJOR_STEPS_MIN = 2
MAJOR_STEPS_MAX = 20


def clampedMajorSteps(steps: int) -> int:
    """0 means "the style's own"; anything else stays within what a dial can draw."""
    return 0 if steps == 0 else max(MAJOR_STEPS_MIN, min(steps, MAJOR_STEPS_MAX))


@dataclass(frozen=True)
class GaugeDesign:
    """Everything a profile decides about how the gauge looks. Values of "auto" mean
    "use the gauge style's own default"."""

    gaugeStyle: str
    needleStyle: str
    needleColor: str
    zoneMode: str
    accentColor: str
    numberColor: str
    dialColor: str
    needleThickness: float
    fontFamily: str
    zones: Zones
    bezelLightColor: str
    bezelDarkColor: str
    tickColor: str
    hubRingColor: str = "auto"
    hubCapColor: str = "auto"
    needleTailColor: str = "auto"
    innerRingColor: str = "auto"
    labelColor: str = "auto"
    litColor: str = "auto"
    unlitColor: str = "auto"
    ledOnColor: str = "auto"
    ledOffColor: str = "auto"
    gradientLowColor: str = "auto"
    gradientMidColor: str = "auto"
    gradientHighColor: str = "auto"
    labelFontFamily: str = "auto"
    labelText: str = "auto"
    majorSteps: int = 0
    showTicks: bool = True
    showNumbers: bool = True
    showLabel: bool = True
    showReadout: bool = True
    showZoneSector: bool = True
    showGlow: bool = True
    glowColor: str = "auto"
    majorTickColor: str = "auto"
    cardColor: str = "auto"
    cardTextColor: str = "auto"
    cardMutedColor: str = "auto"
    cardFontFamily: str = "auto"
    barTrackColor: str = "auto"
    percentageColor: str = "auto"
    percentageShadowColor: str = "auto"

    def replacing(self, **changes) -> "GaugeDesign":
        return replace(self, **changes)

    def toDict(self) -> dict:
        return {**{field.name: getattr(self, field.name) for field in fields(self)}, "zones": self.zones.toDict()}

    @classmethod
    def fromDict(cls, saved: dict, default: "GaugeDesign") -> "GaugeDesign":
        """Rebuilds a design from saved values; anything missing comes from `default`."""
        values = {field.name: saved.get(field.name, getattr(default, field.name)) for field in fields(cls)}
        values["zones"] = Zones.fromDict(saved.get("zones", {}), default.zones)
        values["needleThickness"] = float(values["needleThickness"])
        values["majorSteps"] = clampedMajorSteps(int(values["majorSteps"]))
        for switch in SWITCHES:
            values[switch] = bool(values[switch])
        return cls(**values)
