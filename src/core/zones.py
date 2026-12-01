from dataclasses import dataclass, asdict, replace


@dataclass(frozen=True)
class Zones:
    """The three color zones of a gauge: safe below `warnThreshold`, warn up to
    `criticalThreshold`, critical from there on. The single place that decides a value's color."""

    warnThreshold: int
    criticalThreshold: int
    safeColor: str
    warnColor: str
    criticalColor: str

    def __post_init__(self):
        if self.warnThreshold < 0 or self.warnThreshold > self.criticalThreshold:
            raise ValueError("Thresholds must satisfy 0 <= warn <= critical")

    def replacing(self, **changes) -> "Zones":
        return replace(self, **changes)

    def colorFor(self, value: float, safeColor: str | None = None) -> str:
        if value >= self.criticalThreshold:
            return self.criticalColor
        if value >= self.warnThreshold:
            return self.warnColor
        return self.safeColor if safeColor is None else safeColor

    def warnFraction(self, scaleMax: int) -> float:
        return self.warnThreshold / scaleMax

    def criticalFraction(self, scaleMax: int) -> float:
        return self.criticalThreshold / scaleMax

    def toDict(self) -> dict:
        return asdict(self)

    @classmethod
    def fromDict(cls, saved: dict, default: "Zones") -> "Zones":
        """Rebuilds zones from saved values, taking whatever is missing (or invalid) from `default`."""
        base = default.toDict()
        try:
            return cls(**{**base, **{key: saved[key] for key in base if key in saved}})
        except ValueError:
            return default
