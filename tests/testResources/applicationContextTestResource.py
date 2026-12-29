from src.applicationContext import ApplicationContext
from src.config.configManager import ConfigManager


class InMemorySettingsStore:
    """Stands in for the disk: keeps what would have been written."""

    def __init__(self, stored=None):
        self.stored = stored or {}
        self.saveCount = 0

    def load(self):
        return dict(self.stored)

    def save(self, values):
        self.stored = dict(values)
        self.saveCount += 1


class RecordingProcessManager:
    """Stands in for Win32: runs the processes it is given, and keeps the names it was asked for."""

    def __init__(self):
        self.gdiCount = 42
        self.namesAsked = None
        self.running = []

    def processesNamed(self, names):
        self.namesAsked = names
        return list(self.running)

    def gdiCountFor(self, process):
        return self.gdiCount


class RecordingNotifier:
    """Stands in for the desktop notifications: keeps what was published."""

    def __init__(self):
        self.published = []

    def publish(self, event):
        self.published.append(event)


class ApplicationContextTestResource:
    # ====================== ACCESSING - DOUBLES ====================== #

    def settingsStore(self, stored=None) -> InMemorySettingsStore:
        return InMemorySettingsStore(stored)

    def processManager(self) -> RecordingProcessManager:
        return RecordingProcessManager()

    def notifier(self) -> RecordingNotifier:
        return RecordingNotifier()

    # ====================== ACCESSING - CONTEXTS ====================== #

    def contextWith(self, environment=None, settingsStore=None, processManager=None,
                    notifier=None) -> ApplicationContext:
        """A context on the doubles: nothing touches the disk, Win32 or the desktop. Whatever is not
        given starts empty."""
        return ApplicationContext(
            processManager=processManager or self.processManager(),
            configManager=ConfigManager(environment=environment or {}),
            notifier=notifier or self.notifier(),
            settingsStore=settingsStore or self.settingsStore(),
        )

    def contextStyled(self, gaugeStyle: str, **changes) -> ApplicationContext:
        """A context whose design is the default one, in the given gauge style and with the given changes."""
        context = self.contextWith()
        context.setDesign(context.design().replacing(gaugeStyle=gaugeStyle, **changes))
        return context


applicationContextTestResource = ApplicationContextTestResource()
