from dataclasses import dataclass, fields, replace

from src.core.zones import Zones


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
        return cls(**values)
