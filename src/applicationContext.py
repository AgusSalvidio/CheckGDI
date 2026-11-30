import copy

from src.core.processManager import ProcessManager
from src.config.configManager import ConfigManager, NEEDLE_THICKNESS_MIN, NEEDLE_THICKNESS_MAX
from src.config.settingsStore import SettingsStore
from src.notifications.notifiableEvent import NotifiableEvent
from src.core.process import Process
from src.core.zones import Zones


def _defaultNotifier():
    # Imported lazily: the Notifier module needs pywin32, which injected notifiers don't.
    from src.notifications.notifier import Notifier
    return Notifier()


# Every one of these fields lives inside a profile and is swapped in/out when the user
# switches profiles. `viewStyle` is intentionally excluded — it's global, not per-profile.
PROFILE_FIELDS = (
    "gaugeStyle", "needleStyle", "needleColor", "zoneMode",
    "accentColor", "numberColor", "dialColor", "needleThickness", "fontFamily",
)


class ApplicationContext:
    def __init__(self, processManager=None, configManager=None, notifier=None, settingsStore=None):
        self._processManager = processManager or ProcessManager()
        self._configManager = configManager or ConfigManager()
        self._notifier = notifier or _defaultNotifier()
        self._settingsStore = settingsStore or SettingsStore()
        # Runtime-overridable display settings, seeded from .env for the "Default" profile, then
        # overridden by whatever profiles/selection were last persisted from the UI (if any)
        saved = self._settingsStore.load()
        self._viewStyle = saved.get("viewStyle", self._configManager.viewStyle())
        self._windowGeometry = saved.get("windowGeometry")

        defaultProfile = {field: getattr(self._configManager, field)() for field in PROFILE_FIELDS}
        self._defaultZones = self._configManager.zones()
        defaultProfile["zones"] = self._defaultZones.toDict()

        self._profiles: dict = saved.get("profiles") or {}
        if not self._profiles:
            # Migrate a pre-profiles flat settings file (last-selected values) into "Default"
            self._profiles["Default"] = {
                field: saved.get(field, defaultProfile[field]) for field in (*PROFILE_FIELDS, "zones")
            }
        else:
            # Backfill any field added after a profile was saved (e.g. fontFamily) so older
            # settings files don't blow up on a missing key.
            for profileValues in self._profiles.values():
                for field in (*PROFILE_FIELDS, "zones"):
                    profileValues.setdefault(field, defaultProfile[field])

        self._activeProfile = saved.get("activeProfile", next(iter(self._profiles)))
        if self._activeProfile not in self._profiles:
            self._activeProfile = next(iter(self._profiles))

        self._values: dict = {}
        self._applyProfileValues(self._profiles[self._activeProfile])

        # While an edit session is open (settings dialog), changes are previewed live but
        # only written to disk once the session is committed — see beginEditSession() below.
        self._persistenceSuspended = False
        self._sessionSnapshot: dict | None = None

    def _applyProfileValues(self, values: dict) -> None:
        self._values = {field: values[field] for field in PROFILE_FIELDS}
        self._values["needleThickness"] = float(self._values["needleThickness"])
        # Saved zones may be partial: whatever is missing comes from the environment.
        self._zones = Zones.fromDict(values["zones"], self._defaultZones)

    def _currentProfileValues(self) -> dict:
        return {**self._values, "zones": self._zones.toDict()}

    def _field(self, name: str):
        return self._values[name]

    def _setField(self, name: str, value) -> None:
        self._values[name] = value
        self._persistSettings()

    def _persistSettings(self) -> None:
        self._profiles[self._activeProfile] = self._currentProfileValues()
        if self._persistenceSuspended:
            return
        self._settingsStore.save({
            "viewStyle": self._viewStyle,
            "activeProfile": self._activeProfile,
            "profiles": self._profiles,
        })

    # ── Edit session (save/cancel workflow for the settings dialog) ─────────────

    def beginEditSession(self) -> None:
        """Snapshots the current state and stops writes to disk until commit/cancel,
        so the user can experiment (switch profiles, tweak colors) without touching
        the persisted file unless they explicitly choose to keep the changes."""
        if self._persistenceSuspended:
            return
        self._sessionSnapshot = {
            "viewStyle": self._viewStyle,
            "activeProfile": self._activeProfile,
            "profiles": copy.deepcopy(self._profiles),
        }
        self._persistenceSuspended = True

    def commitEditSession(self) -> None:
        """Keeps whatever is currently applied and writes it to disk."""
        self._persistenceSuspended = False
        self._sessionSnapshot = None
        self._persistSettings()

    def cancelEditSession(self) -> None:
        """Throws away every change made since beginEditSession() and restores the
        pre-session state (disk was never touched, so nothing needs to be re-saved)."""
        self._persistenceSuspended = False
        if self._sessionSnapshot is None:
            return
        self._viewStyle = self._sessionSnapshot["viewStyle"]
        self._profiles = self._sessionSnapshot["profiles"]
        self._activeProfile = self._sessionSnapshot["activeProfile"]
        self._applyProfileValues(self._profiles[self._activeProfile])
        self._sessionSnapshot = None

    # ── Processes ─────────────────────────────────────────────────────────────

    def loadedProcesses(self) -> list[Process]:
        return self._processManager.processesNamed(self._configManager.processNames())

    def gdiCountFor(self, process: Process) -> int | None:
        return self._processManager.gdiCountFor(process)

    # ── Thresholds ────────────────────────────────────────────────────────────

    # Notifications read these straight from the environment; the visual zones live in the profile.
    def gdiWarnThreshold(self) -> int:
        return self._configManager.gdiWarnThreshold()

    def gdiCriticalThreshold(self) -> int:
        return self._configManager.gdiCriticalThreshold()

    def gdiMax(self) -> int:
        return self._configManager.gdiMax()

    # ── Polling ───────────────────────────────────────────────────────────────

    def pollInterval(self) -> int:
        return self._configManager.pollInterval()

    # ── Notifications ─────────────────────────────────────────────────────────

    def notificationEnabled(self) -> bool:
        return self._configManager.notificationEnabled()

    def notificationCooldown(self) -> int:
        return self._configManager.notificationCooldown()

    def publish(self, event: NotifiableEvent) -> None:
        self._notifier.publish(event)

    # ── Display ───────────────────────────────────────────────────────────────

    def showBar(self) -> bool:
        return self._configManager.showBar()

    def showPercentage(self) -> bool:
        return self._configManager.showPercentage()

    def viewStyle(self) -> str:
        return self._viewStyle

    def setViewStyle(self, viewStyle: str) -> None:
        self._viewStyle = viewStyle
        self._persistSettings()

    def windowGeometry(self) -> str | None:
        return self._windowGeometry

    def setWindowGeometry(self, geometry: str) -> None:
        """Persisted independently of the edit session/profiles, always straight to disk,
        merged on top of whatever is currently saved there (not the in-memory state) so an
        in-progress, uncommitted settings edit never leaks to disk via a window resize."""
        self._windowGeometry = geometry
        onDisk = self._settingsStore.load()
        onDisk["windowGeometry"] = geometry
        self._settingsStore.save(onDisk)

    def gaugeStyle(self) -> str:
        return self._field("gaugeStyle")

    def setGaugeStyle(self, gaugeStyle: str) -> None:
        self._setField("gaugeStyle", gaugeStyle)

    def needleStyle(self) -> str:
        return self._field("needleStyle")

    def setNeedleStyle(self, needleStyle: str) -> None:
        self._setField("needleStyle", needleStyle)

    def needleColor(self) -> str:
        return self._field("needleColor")

    def setNeedleColor(self, needleColor: str) -> None:
        self._setField("needleColor", needleColor)

    def zoneMode(self) -> str:
        return self._field("zoneMode")

    def setZoneMode(self, zoneMode: str) -> None:
        self._setField("zoneMode", zoneMode)

    def accentColor(self) -> str:
        return self._field("accentColor")

    def setAccentColor(self, accentColor: str) -> None:
        self._setField("accentColor", accentColor)

    def numberColor(self) -> str:
        return self._field("numberColor")

    def setNumberColor(self, numberColor: str) -> None:
        self._setField("numberColor", numberColor)

    def dialColor(self) -> str:
        return self._field("dialColor")

    def setDialColor(self, dialColor: str) -> None:
        self._setField("dialColor", dialColor)

    def fontFamily(self) -> str:
        return self._field("fontFamily")

    def setFontFamily(self, fontFamily: str) -> None:
        self._setField("fontFamily", fontFamily)

    def needleThickness(self) -> float:
        return self._field("needleThickness")

    def setNeedleThickness(self, needleThickness: float) -> None:
        clamped = max(NEEDLE_THICKNESS_MIN, min(float(needleThickness), NEEDLE_THICKNESS_MAX))
        self._setField("needleThickness", clamped)

    def zones(self) -> Zones:
        return self._zones

    def setZones(self, zones: Zones) -> None:
        self._zones = zones
        self._persistSettings()

    # ── Profiles ──────────────────────────────────────────────────────────────

    def profileNames(self) -> list[str]:
        return list(self._profiles.keys())

    def activeProfile(self) -> str:
        return self._activeProfile

    def setActiveProfile(self, name: str) -> None:
        if name not in self._profiles or name == self._activeProfile:
            return
        self._activeProfile = name
        self._applyProfileValues(self._profiles[name])
        self._persistSettings()

    def createProfile(self, name: str) -> None:
        name = name.strip()
        if not name or name in self._profiles:
            return
        self._profiles[name] = self._currentProfileValues()
        self._activeProfile = name
        self._persistSettings()

    def renameProfile(self, oldName: str, newName: str) -> None:
        newName = newName.strip()
        if not newName or oldName not in self._profiles or newName == oldName or newName in self._profiles:
            return
        # dict insertion order is preserved on rename, so rebuild it to keep the profile's position.
        self._profiles = {
            (newName if key == oldName else key): value for key, value in self._profiles.items()
        }
        if self._activeProfile == oldName:
            self._activeProfile = newName
        self._persistSettings()

    def deleteProfile(self, name: str) -> None:
        if name not in self._profiles or len(self._profiles) <= 1:
            return
        del self._profiles[name]
        if self._activeProfile == name:
            self._activeProfile = next(iter(self._profiles))
            self._applyProfileValues(self._profiles[self._activeProfile])
        self._persistSettings()
