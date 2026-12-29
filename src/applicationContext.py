import copy

from src.core.processManagers import processManagerFor
from src.config.configManager import ConfigManager
from src.config.settingsStore import SettingsStore
from src.notifications.notifiableEvent import NotifiableEvent
from src.notifications.notifiers import notifierFor
from src.core.process import Process
from src.core.processLabels import ProcessLabels
from src.core.designAccess import DesignAccess
from src.core.gaugeDesign import GaugeDesign
from src.core.windowContext import WindowContext
from src.core.zones import Zones

APP_TITLE = "GDI Monitor"


class ApplicationContext(DesignAccess):
    def __init__(self, processManager=None, configManager=None, notifier=None, settingsStore=None):
        self._processManager = processManager or processManagerFor()
        self._configManager = configManager or ConfigManager()
        self._notifier = notifier or notifierFor()
        self._settingsStore = settingsStore or SettingsStore()
        # Runtime-overridable display settings, seeded from .env for the "Default" profile, then
        # overridden by whatever profiles/selection were last persisted from the UI (if any)
        saved = self._settingsStore.load()
        self._viewStyle = saved.get("viewStyle", self._configManager.viewStyle())
        self._windowGeometry = saved.get("windowGeometry")
        self._processLabels = ProcessLabels.fromDict(saved.get("processLabels"))
        self._windowContexts: dict[int, WindowContext] = {}
        self._detachedProcesses: dict[int, Process] = {}
        self._rememberDetached = saved.get("rememberDetached", True) is not False
        self._detachedMemory = self._validCounts(saved.get("detachedWindows"))
        self._memoryRestored = False

        # A profile is a saved design. Filling it from the environment design backfills anything
        # added after the profile was saved, so older settings files keep loading.
        self._defaultDesign = self._configManager.gaugeDesign()
        savedProfiles = saved.get("profiles")
        if not savedProfiles:
            # A pre-profiles flat settings file (last-selected values) becomes the "Default" profile
            savedProfiles = {"Default": saved}
        self._profiles: dict = {
            name: GaugeDesign.fromDict(values, self._defaultDesign).toDict() for name, values in savedProfiles.items()
        }

        self._activeProfile = saved.get("activeProfile", next(iter(self._profiles)))
        if self._activeProfile not in self._profiles:
            self._activeProfile = next(iter(self._profiles))

        self._applyProfileValues(self._profiles[self._activeProfile])

        # While an edit session is open (settings dialog), changes are previewed live but
        # only written to disk once the session is committed — see beginEditSession() below.
        self._persistenceSuspended = False
        self._sessionSnapshot: dict | None = None

    def _applyProfileValues(self, values: dict) -> None:
        self._design = GaugeDesign.fromDict(values, self._defaultDesign)

    def _currentProfileValues(self) -> dict:
        return self._design.toDict()

    def design(self) -> GaugeDesign:
        return self._design

    def setDesign(self, design: GaugeDesign) -> None:
        self._design = design
        self._persistSettings()

    def _persistSettings(self) -> None:
        self._profiles[self._activeProfile] = self._currentProfileValues()
        if self._persistenceSuspended:
            return
        self._settingsStore.save({
            "viewStyle": self._viewStyle,
            "windowGeometry": self._windowGeometry,
            "activeProfile": self._activeProfile,
            "profiles": self._profiles,
            "processLabels": self._processLabels.toDict(),
            "detachedWindows": self._detachedMemory,
            "rememberDetached": self._rememberDetached,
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
        processes = self._processManager.processesNamed(self._configManager.processNames())
        self._processLabels.keepOnly(processes)
        alivePids = {process.pid for process in processes}
        self._windowContexts = {pid: window for pid, window in self._windowContexts.items() if pid in alivePids}
        self._detachedProcesses = {pid: p for pid, p in self._detachedProcesses.items() if pid in alivePids}
        if not self._memoryRestored:
            self._memoryRestored = True
            if self._rememberDetached:
                self._restoreDetached(processes)
        return processes

    def gdiCountFor(self, process: Process) -> int | None:
        return self._processManager.gdiCountFor(process)

    # ── Detached windows ──────────────────────────────────────────────────────

    def detach(self, process: Process) -> None:
        """Takes a process out of the group into a window of its own, with a copy of the current design.
        The made-up process of the previews stays in the group: it is gone as soon as the preview ends."""
        if not process.isSimulated() and not self.isDetached(process):
            self._attachWindow(process)
            self._rememberDetachedWindows()

    def reattach(self, process: Process) -> None:
        if self.isDetached(process):
            del self._windowContexts[process.pid]
            del self._detachedProcesses[process.pid]
            self._rememberDetachedWindows()

    def _attachWindow(self, process: Process) -> None:
        self._windowContexts[process.pid] = WindowContext(self, self._design)
        self._detachedProcesses[process.pid] = process

    def _restoreDetached(self, running: list[Process]) -> None:
        """PIDs change between runs, so what was remembered is how many instances of each executable
        had a window of its own: the same number of those running now (lowest PID first) get one."""
        for executable, count in self._detachedMemory.items():
            candidates = sorted((p for p in running if p.name == executable), key=lambda p: p.pid)
            for process in candidates[:count]:
                self._attachWindow(process)

    def _rememberDetachedWindows(self) -> None:
        counts: dict[str, int] = {}
        for process in self._detachedProcesses.values():
            counts[process.name] = counts.get(process.name, 0) + 1
        self._detachedMemory = counts
        self._saveStraightToDisk("detachedWindows", counts)

    @staticmethod
    def _validCounts(saved) -> dict[str, int]:
        if not isinstance(saved, dict):
            return {}
        return {
            name: count for name, count in saved.items()
            if name and isinstance(name, str) and isinstance(count, int) and not isinstance(count, bool) and count > 0
        }

    def rememberDetached(self) -> bool:
        return self._rememberDetached

    def setRememberDetached(self, remember: bool) -> None:
        self._rememberDetached = remember
        self._saveStraightToDisk("rememberDetached", remember)

    def isDetached(self, process: Process) -> bool:
        return process.pid in self._windowContexts

    def windowContextFor(self, process: Process) -> WindowContext | None:
        return self._windowContexts.get(process.pid)

    # ── Process names ─────────────────────────────────────────────────────────

    def displayNameFor(self, process: Process) -> str:
        return self._processLabels.displayNameFor(process)

    def nameOf(self, process: Process) -> str | None:
        return self._processLabels.nameFor(process)

    def windowTitleFor(self, processes: list[Process]) -> str:
        """A window showing exactly one named process is titled with that name (it shows in the taskbar
        and Alt-Tab); any other window keeps the app name."""
        if len(processes) == 1:
            return self._processLabels.nameFor(processes[0]) or APP_TITLE
        return APP_TITLE

    def renameProcess(self, process: Process, name: str) -> None:
        self._processLabels.rename(process, name)
        self._saveLabels()

    def suggestedNameFor(self, process: Process) -> str | None:
        return self._processLabels.suggestionFor(process)

    def acceptSuggestedName(self, process: Process) -> None:
        self._processLabels.acceptSuggestion(process)
        self._saveLabels()

    def _saveLabels(self) -> None:
        self._saveStraightToDisk("processLabels", self._processLabels.toDict())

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
        self._windowGeometry = geometry
        self._saveStraightToDisk("windowGeometry", geometry)

    def _saveStraightToDisk(self, key: str, value) -> None:
        """Persisted independently of the edit session/profiles, always straight to disk,
        merged on top of whatever is currently saved there (not the in-memory state) so an
        in-progress, uncommitted settings edit never leaks to disk."""
        onDisk = self._settingsStore.load()
        onDisk[key] = value
        self._settingsStore.save(onDisk)

    def defaultZones(self) -> Zones:
        """The zones a profile starts from: the environment's, whatever the profile changed since."""
        return self._defaultDesign.zones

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
