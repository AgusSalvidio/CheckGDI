from src.core.processManagers import processManagerFor
from src.config.configManager import ConfigManager
from src.config.settingsStore import SettingsStore
from src.notifications.notifiableEvent import NotifiableEvent
from src.notifications.notifiers import notifierFor
from src.core.process import Process
from src.core.processLabels import ProcessLabels
from src.core.designAccess import DesignAccess
from src.core.detachedWindows import DetachedWindows
from src.core.gaugeDesign import GaugeDesign
from src.core.profiles import Profiles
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
        self._detachedWindows = DetachedWindows(
            self, saved.get("detachedWindows"), remember=saved.get("rememberDetached", True) is not False)

        self._defaultDesign = self._configManager.gaugeDesign()
        self._profiles = Profiles.fromSaved(saved, self._defaultDesign)

        # While an edit session is open (settings dialog), changes are previewed live but
        # only written to disk once the session is committed — see beginEditSession() below.
        self._persistenceSuspended = False
        self._sessionSnapshot: tuple[str, Profiles] | None = None

    def design(self) -> GaugeDesign:
        return self._profiles.activeDesign()

    def setDesign(self, design: GaugeDesign) -> None:
        self._profiles.setActiveDesign(design)
        self._persistSettings()

    def _persistSettings(self) -> None:
        if self._persistenceSuspended:
            return
        self._settingsStore.save({
            "viewStyle": self._viewStyle,
            "windowGeometry": self._windowGeometry,
            "activeProfile": self._profiles.active(),
            "profiles": self._profiles.toDict(),
            "processLabels": self._processLabels.toDict(),
            "detachedWindows": self._detachedWindows.remembered(),
            "rememberDetached": self._detachedWindows.remembers(),
        })

    # ── Edit session (save/cancel workflow for the settings dialog) ─────────────

    def beginEditSession(self) -> None:
        """Snapshots the current state and stops writes to disk until commit/cancel,
        so the user can experiment (switch profiles, tweak colors) without touching
        the persisted file unless they explicitly choose to keep the changes."""
        if self._persistenceSuspended:
            return
        self._sessionSnapshot = (self._viewStyle, self._profiles.copy())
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
        self._viewStyle, self._profiles = self._sessionSnapshot
        self._sessionSnapshot = None

    # ── Processes ─────────────────────────────────────────────────────────────

    def loadedProcesses(self) -> list[Process]:
        processes = self._processManager.processesNamed(self._configManager.processNames())
        self._processLabels.keepOnly(processes)
        self._detachedWindows.keepOnly(processes, self.design())
        return processes

    def gdiCountFor(self, process: Process) -> int | None:
        return self._processManager.gdiCountFor(process)

    # ── Detached windows ──────────────────────────────────────────────────────

    def detach(self, process: Process) -> None:
        """Takes a process out of the group into a window of its own, with a copy of the current design."""
        if self._detachedWindows.detach(process, self.design()):
            self._saveStraightToDisk("detachedWindows", self._detachedWindows.remembered())

    def reattach(self, process: Process) -> None:
        if self._detachedWindows.reattach(process):
            self._saveStraightToDisk("detachedWindows", self._detachedWindows.remembered())

    def rememberDetached(self) -> bool:
        return self._detachedWindows.remembers()

    def setRememberDetached(self, remember: bool) -> None:
        self._detachedWindows.setRemembers(remember)
        self._saveStraightToDisk("rememberDetached", remember)

    def isDetached(self, process: Process) -> bool:
        return self._detachedWindows.isDetached(process)

    def windowContextFor(self, process: Process) -> WindowContext | None:
        return self._detachedWindows.windowContextFor(process)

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
        return self._profiles.names()

    def activeProfile(self) -> str:
        return self._profiles.active()

    def setActiveProfile(self, name: str) -> None:
        if self._profiles.select(name):
            self._persistSettings()

    def createProfile(self, name: str) -> None:
        if self._profiles.create(name):
            self._persistSettings()

    def renameProfile(self, oldName: str, newName: str) -> None:
        if self._profiles.rename(oldName, newName):
            self._persistSettings()

    def deleteProfile(self, name: str) -> None:
        if self._profiles.delete(name):
            self._persistSettings()
