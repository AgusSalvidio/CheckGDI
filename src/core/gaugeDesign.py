from dataclasses import dataclass, fields, replace

from src.core.zones import Zones

NEEDLE_THICKNESS_MIN = 0.5
NEEDLE_THICKNESS_MAX = 3.0

# The design elements that can be shown or hidden.
SWITCHES = ("showTicks", "showNumbers", "showLabel", "showReadout", "showZoneSector", "showGlow")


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
    showTicks: bool = True
    showNumbers: bool = True
    showLabel: bool = True
    showReadout: bool = True
    showZoneSector: bool = True
    showGlow: bool = True
    glowColor: str = "auto"
    majorTickColor: str = "auto"
    readoutBoxColor: str = "auto"
    cardColor: str = "auto"
    cardTextColor: str = "auto"
    cardMutedColor: str = "auto"
    cardFontFamily: str = "auto"
    barTrackColor: str = "auto"
    percentageColor: str = "auto"
    percentageShadowColor: str = "auto"

    def __post_init__(self) -> None:
        thickness = max(NEEDLE_THICKNESS_MIN, min(float(self.needleThickness), NEEDLE_THICKNESS_MAX))
        object.__setattr__(self, "needleThickness", thickness)  # the only way to set a value of a frozen dataclass

    def replacing(self, **changes) -> "GaugeDesign":
        return replace(self, **changes)

    def orDefault(self, field: str, default):
        """The value of a field, or `default` while the design leaves it as "auto"."""
        value = getattr(self, field)
        return default if value == "auto" else value

    def toDict(self) -> dict:
        return {**{field.name: getattr(self, field.name) for field in fields(self)}, "zones": self.zones.toDict()}

    @classmethod
    def fromDict(cls, saved: dict, default: "GaugeDesign") -> "GaugeDesign":
        """Rebuilds a design from saved values; anything missing comes from `default`."""
        values = {field.name: saved.get(field.name, getattr(default, field.name)) for field in fields(cls)}
        values["zones"] = Zones.fromDict(saved.get("zones", {}), default.zones)
        for switch in SWITCHES:
            values[switch] = bool(values[switch])
        return cls(**values)
