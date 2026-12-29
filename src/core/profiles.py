from src.core.gaugeDesign import GaugeDesign


class Profiles:
    """The saved designs, each under a name, and the one in use. There is always at least one."""

    def __init__(self, designs: dict[str, GaugeDesign], active: str):
        if not designs:
            raise ValueError("There must be at least one profile")
        self._designs = dict(designs)
        self._active = active if active in designs else next(iter(designs))

    @classmethod
    def fromSaved(cls, saved: dict, default: GaugeDesign) -> "Profiles":
        """Filling each profile from `default` backfills anything added after it was saved, so older
        settings files keep loading. A file from before profiles (one flat set of values) becomes the
        "Default" profile."""
        savedProfiles = saved.get("profiles") or {"Default": saved}
        designs = {name: GaugeDesign.fromDict(values, default) for name, values in savedProfiles.items()}
        return cls(designs, saved.get("activeProfile"))

    def names(self) -> list[str]:
        return list(self._designs)

    def active(self) -> str:
        return self._active

    def activeDesign(self) -> GaugeDesign:
        return self._designs[self._active]

    def setActiveDesign(self, design: GaugeDesign) -> None:
        self._designs[self._active] = design

    def select(self, name: str) -> bool:
        if name not in self._designs or name == self._active:
            return False
        self._active = name
        return True

    def create(self, name: str) -> bool:
        """Adds a profile with a copy of the active design, and makes it the active one."""
        name = name.strip()
        if not name or name in self._designs:
            return False
        self._designs[name] = self.activeDesign()
        self._active = name
        return True

    def rename(self, oldName: str, newName: str) -> bool:
        newName = newName.strip()
        if not newName or oldName not in self._designs or newName in self._designs:
            return False
        # Rebuilt rather than re-keyed, so the profile keeps its position.
        self._designs = {(newName if name == oldName else name): design for name, design in self._designs.items()}
        if self._active == oldName:
            self._active = newName
        return True

    def delete(self, name: str) -> bool:
        """Deleting the active profile makes the first one active. The last profile is kept."""
        if name not in self._designs or len(self._designs) <= 1:
            return False
        del self._designs[name]
        if self._active == name:
            self._active = next(iter(self._designs))
        return True

    def copy(self) -> "Profiles":
        return Profiles(self._designs, self._active)

    def toDict(self) -> dict:
        return {name: design.toDict() for name, design in self._designs.items()}
