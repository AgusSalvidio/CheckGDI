import json
import unittest

from src.applicationContext import ApplicationContext
from src.config.configManager import ConfigManager, NEEDLE_THICKNESS_MAX
from src.core.process import Process
from src.core.zones import Zones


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
    def __init__(self):
        self.namesAsked = None
        self.running = []

    def processesNamed(self, names):
        self.namesAsked = names
        return list(self.running)

    def gdiCountFor(self, process):
        return 42


class RecordingNotifier:
    def __init__(self):
        self.published = []

    def publish(self, event):
        self.published.append(event)


class ApplicationContextTest(unittest.TestCase):
    def contextWith(self, stored=None, **environment):
        self.store = InMemorySettingsStore(stored)
        self.processManager = RecordingProcessManager()
        self.notifier = RecordingNotifier()
        return ApplicationContext(
            processManager=self.processManager,
            configManager=ConfigManager(environment=environment),
            notifier=self.notifier,
            settingsStore=self.store,
        )

    # ── Starting values ───────────────────────────────────────────────────────

    def testStartsWithADefaultProfileSeededFromTheEnvironment(self):
        context = self.contextWith(GAUGE_STYLE="retro", NEEDLE_THICKNESS="2")

        self.assertEqual(["Default"], context.profileNames())
        self.assertEqual("Default", context.activeProfile())
        self.assertEqual("retro", context.gaugeStyle())
        self.assertEqual(2.0, context.needleThickness())

    def testSavedValuesWinOverTheEnvironment(self):
        context = self.contextWith(
            stored={"viewStyle": "gauge", "activeProfile": "Night", "profiles": {"Night": {"gaugeStyle": "jdm"}}},
            GAUGE_STYLE="retro", VIEW_STYLE="bars",
        )

        self.assertEqual("gauge", context.viewStyle())
        self.assertEqual("Night", context.activeProfile())
        self.assertEqual("jdm", context.gaugeStyle())

    def testAProfileSavedBeforeAFieldExistedGetsTheEnvironmentValueForIt(self):
        context = self.contextWith(
            stored={"profiles": {"Old": {"gaugeStyle": "jdm"}}}, GAUGE_FONT_FAMILY="Consolas",
        )

        self.assertEqual("jdm", context.gaugeStyle())
        self.assertEqual("consolas", context.fontFamily())

    def testASettingsFileFromBeforeProfilesBecomesTheDefaultProfile(self):
        context = self.contextWith(stored={"gaugeStyle": "veglia", "needleStyle": "slim"})

        self.assertEqual(["Default"], context.profileNames())
        self.assertEqual("veglia", context.gaugeStyle())
        self.assertEqual("slim", context.needleStyle())

    def testFallsBackToTheFirstProfileWhenTheActiveOneDoesNotExist(self):
        context = self.contextWith(stored={"activeProfile": "Gone", "profiles": {"Night": {}}})

        self.assertEqual("Night", context.activeProfile())

    # ── Profiles ──────────────────────────────────────────────────────────────

    def testCreatingAProfileCopiesTheCurrentValuesAndMakesItActive(self):
        context = self.contextWith()
        context.setGaugeStyle("jdm")

        context.createProfile("Night")

        self.assertEqual(["Default", "Night"], context.profileNames())
        self.assertEqual("Night", context.activeProfile())
        self.assertEqual("jdm", context.gaugeStyle())

    def testCreatingAProfileIgnoresBlankAndRepeatedNames(self):
        context = self.contextWith()

        context.createProfile("   ")
        context.createProfile("Default")

        self.assertEqual(["Default"], context.profileNames())

    def testChangesStayInTheProfileTheyWereMadeIn(self):
        context = self.contextWith()
        context.createProfile("Night")
        context.setGaugeStyle("jdm")

        context.setActiveProfile("Default")

        self.assertEqual("classic", context.gaugeStyle())

    def testRenamingKeepsTheProfilePositionAndActiveSelection(self):
        context = self.contextWith(stored={"activeProfile": "B", "profiles": {"A": {}, "B": {}, "C": {}}})

        context.renameProfile("B", "Beta")

        self.assertEqual(["A", "Beta", "C"], context.profileNames())
        self.assertEqual("Beta", context.activeProfile())

    def testRenamingToAnExistingNameChangesNothing(self):
        context = self.contextWith(stored={"profiles": {"A": {}, "B": {}}})

        context.renameProfile("A", "B")

        self.assertEqual(["A", "B"], context.profileNames())

    def testTheLastProfileCannotBeDeleted(self):
        context = self.contextWith()

        context.deleteProfile("Default")

        self.assertEqual(["Default"], context.profileNames())

    def testDeletingTheActiveProfileActivatesTheFirstOne(self):
        context = self.contextWith(stored={"activeProfile": "B", "profiles": {"A": {"gaugeStyle": "retro"}, "B": {}}})

        context.deleteProfile("B")

        self.assertEqual("A", context.activeProfile())
        self.assertEqual("retro", context.gaugeStyle())

    def testNeedleThicknessIsClamped(self):
        context = self.contextWith()

        context.setNeedleThickness(99)

        self.assertEqual(NEEDLE_THICKNESS_MAX, context.needleThickness())

    # ── Edit session ──────────────────────────────────────────────────────────

    def testEditsOutsideASessionAreWrittenRightAway(self):
        context = self.contextWith()

        context.setGaugeStyle("jdm")

        self.assertEqual("jdm", self.store.stored["profiles"]["Default"]["gaugeStyle"])

    def testNothingIsWrittenWhileASessionIsOpen(self):
        context = self.contextWith()
        context.beginEditSession()
        savesBefore = self.store.saveCount

        context.setGaugeStyle("jdm")
        context.createProfile("Night")

        self.assertEqual(savesBefore, self.store.saveCount)
        self.assertEqual("jdm", context.gaugeStyle())

    def testCommittingASessionWritesTheChanges(self):
        context = self.contextWith()
        context.beginEditSession()
        context.setGaugeStyle("jdm")

        context.commitEditSession()

        self.assertEqual("jdm", self.store.stored["profiles"]["Default"]["gaugeStyle"])

    def testCancellingASessionRestoresProfilesAndSelection(self):
        context = self.contextWith()
        context.beginEditSession()
        context.setGaugeStyle("jdm")
        context.createProfile("Night")
        context.setViewStyle("gauge")

        context.cancelEditSession()

        self.assertEqual(["Default"], context.profileNames())
        self.assertEqual("Default", context.activeProfile())
        self.assertEqual("classic", context.gaugeStyle())
        self.assertEqual("bars", context.viewStyle())

    def testCancellingASessionWritesNothing(self):
        context = self.contextWith()
        context.beginEditSession()
        savesBefore = self.store.saveCount
        context.setGaugeStyle("jdm")

        context.cancelEditSession()

        self.assertEqual(savesBefore, self.store.saveCount)

    # ── Window geometry ───────────────────────────────────────────────────────

    def testGeometryIsWrittenEvenWhileASessionIsOpenWithoutLeakingUncommittedEdits(self):
        context = self.contextWith()
        context.beginEditSession()
        context.setGaugeStyle("jdm")

        context.setWindowGeometry("300x300+10+10")

        self.assertEqual("300x300+10+10", self.store.stored["windowGeometry"])
        self.assertNotIn("profiles", self.store.stored)

    def testTheGeometrySurvivesEveryOtherSave(self):
        def committedEdit(context):
            context.beginEditSession()
            context.setGaugeStyle("retro")
            context.commitEditSession()

        changes = {
            "view style": lambda context: context.setViewStyle("gauge"),
            "design": lambda context: context.setDesign(context.design().replacing(gaugeStyle="retro")),
            "settings dialog": committedEdit,
        }
        for name, change in changes.items():
            with self.subTest(change=name):
                context = self.contextWith()
                context.setWindowGeometry("300x300+10+10")

                change(context)

                self.assertEqual("300x300+10+10", self.reloadedFrom(self.store).windowGeometry())

    # ── Process names ─────────────────────────────────────────────────────────

    def testARenamedProcessIsShownWithItsName(self):
        context = self.contextWith()
        abt = Process.composedOf(name="abt.exe", pid=10, description="ABT Client")

        self.assertEqual("ABT Client", context.displayNameFor(abt))
        self.assertIsNone(context.nameOf(abt))
        context.renameProcess(abt, "Caja 1")

        self.assertEqual("Caja 1", context.displayNameFor(abt))
        self.assertEqual("Caja 1", context.nameOf(abt))

    def testTheLastNameOfEachExecutableIsSavedStraightToDisk(self):
        context = self.contextWith()
        context.beginEditSession()
        context.setGaugeStyle("jdm")

        context.renameProcess(Process.composedOf(name="abt.exe", pid=10), "Caja 1")

        self.assertEqual({"abt.exe": "Caja 1"}, self.store.stored["processLabels"])
        self.assertNotIn("profiles", self.store.stored)

    def testSavingTheProfilesKeepsTheSavedNames(self):
        context = self.contextWith()
        context.renameProcess(Process.composedOf(name="abt.exe", pid=10), "Caja 1")

        context.setGaugeStyle("jdm")

        self.assertEqual({"abt.exe": "Caja 1"}, self.store.stored["processLabels"])

    def testASavedNameIsSuggestedToANewInstanceAfterARestart(self):
        context = self.contextWith(stored={"processLabels": {"abt.exe": "Caja 1"}})
        newInstance = Process.composedOf(name="abt.exe", pid=77)

        self.assertEqual("Caja 1", context.suggestedNameFor(newInstance))
        context.acceptSuggestedName(newInstance)

        self.assertEqual("Caja 1", context.displayNameFor(newInstance))
        self.assertIsNone(context.suggestedNameFor(newInstance))

    def testASettingsFileWithoutNamesLoadsFine(self):
        context = self.contextWith(stored={"viewStyle": "gauge"})

        self.assertIsNone(context.suggestedNameFor(Process.composedOf(name="abt.exe", pid=1)))

    # ── Detached windows ──────────────────────────────────────────────────────

    def testADetachedProcessGetsItsOwnCopyOfTheCurrentDesign(self):
        context = self.contextWith(GAUGE_STYLE="retro")
        abt = Process.composedOf(name="abt.exe", pid=10)

        context.detach(abt)

        self.assertTrue(context.isDetached(abt))
        self.assertEqual(context.design(), context.windowContextFor(abt).design())

    def testChangingTheGroupOrTheWindowDesignDoesNotAffectTheOther(self):
        context = self.contextWith()
        abt = Process.composedOf(name="abt.exe", pid=10)
        context.detach(abt)

        context.windowContextFor(abt).setGaugeStyle("jdm")
        self.assertEqual("classic", context.gaugeStyle())
        context.setGaugeStyle("retro")
        self.assertEqual("jdm", context.windowContextFor(abt).gaugeStyle())

    def testDetachingTwiceKeepsTheWindowAndItsDesign(self):
        context = self.contextWith()
        abt = Process.composedOf(name="abt.exe", pid=10)
        context.detach(abt)
        context.windowContextFor(abt).setGaugeStyle("jdm")

        context.detach(abt)

        self.assertEqual("jdm", context.windowContextFor(abt).gaugeStyle())

    def testReattachingBringsTheProcessBackToTheGroup(self):
        context = self.contextWith()
        abt = Process.composedOf(name="abt.exe", pid=10)
        context.detach(abt)

        context.reattach(abt)

        self.assertFalse(context.isDetached(abt))
        self.assertIsNone(context.windowContextFor(abt))

    def testOnlyTheDetachedProcessLeavesTheGroup(self):
        context = self.contextWith()
        first, second = Process.composedOf(name="abt.exe", pid=10), Process.composedOf(name="abt.exe", pid=11)

        context.detach(first)

        self.assertTrue(context.isDetached(first))
        self.assertFalse(context.isDetached(second))

    def testAProcessThatIsNoLongerRunningIsNotDetachedAnyMore(self):
        context = self.contextWith()
        gone = Process.composedOf(name="abt.exe", pid=10)
        self.processManager.running = [gone]
        context.loadedProcesses()
        context.detach(gone)

        self.processManager.running = []
        context.loadedProcesses()

        self.assertFalse(context.isDetached(gone))

    def testDetachingIsNotSavedWithTheProfiles(self):
        context = self.contextWith()

        context.detach(Process.composedOf(name="abt.exe", pid=10))

        self.assertNotIn("profiles", self.store.stored)

    def testTheSimulatedProcessOfThePreviewsCannotBeDetached(self):
        context = self.contextWith()

        context.detach(Process.simulated())

        self.assertFalse(context.isDetached(Process.simulated()))
        self.assertNotIn("detachedWindows", self.store.stored)

    # ── Remembering the detached windows ──────────────────────────────────────

    def testDetachingAndReattachingKeepsTheRememberedCountPerExecutable(self):
        context = self.contextWith()
        first, second = Process.composedOf(name="abt.exe", pid=10), Process.composedOf(name="abt.exe", pid=11)

        context.detach(first)
        context.detach(second)
        self.assertEqual({"abt.exe": 2}, self.store.stored["detachedWindows"])
        context.reattach(first)

        self.assertEqual({"abt.exe": 1}, self.store.stored["detachedWindows"])
        context.reattach(second)
        self.assertEqual({}, self.store.stored["detachedWindows"])

    def testTheRememberedWindowsAreNotPartOfTheEditSession(self):
        context = self.contextWith()
        context.beginEditSession()
        context.setGaugeStyle("jdm")

        context.detach(Process.composedOf(name="abt.exe", pid=10))

        self.assertNotIn("profiles", self.store.stored)

    def testOnStartupTheRememberedNumberOfInstancesIsDetachedLowestPidFirst(self):
        context = self.contextWith(stored={"detachedWindows": {"abt.exe": 1}})
        low, high = Process.composedOf(name="abt.exe", pid=10), Process.composedOf(name="abt.exe", pid=20)
        other = Process.composedOf(name="other.exe", pid=5)
        self.processManager.running = [high, other, low]

        context.loadedProcesses()

        self.assertTrue(context.isDetached(low))
        self.assertFalse(context.isDetached(high))
        self.assertFalse(context.isDetached(other))

    def testRestoringDoesNotRewriteTheMemory(self):
        context = self.contextWith(stored={"detachedWindows": {"abt.exe": 2}})
        self.processManager.running = [Process.composedOf(name="abt.exe", pid=10)]

        context.loadedProcesses()

        self.assertEqual(0, self.store.saveCount)
        self.assertEqual({"abt.exe": 2}, self.store.stored["detachedWindows"])

    def testRestoredWindowsStartFromTheCurrentDesign(self):
        context = self.contextWith(stored={"detachedWindows": {"abt.exe": 1}}, GAUGE_STYLE="retro")
        abt = Process.composedOf(name="abt.exe", pid=10)
        self.processManager.running = [abt]

        context.loadedProcesses()

        self.assertEqual("retro", context.windowContextFor(abt).gaugeStyle())

    def testTheMemoryIsOnlyRestoredOnce(self):
        context = self.contextWith(stored={"detachedWindows": {"abt.exe": 1}})
        abt = Process.composedOf(name="abt.exe", pid=10)
        self.processManager.running = [abt]
        context.loadedProcesses()
        context.reattach(abt)

        context.loadedProcesses()

        self.assertFalse(context.isDetached(abt))

    def testNothingIsRestoredWhenTheOptionIsOff(self):
        context = self.contextWith(stored={"detachedWindows": {"abt.exe": 1}, "rememberDetached": False})
        abt = Process.composedOf(name="abt.exe", pid=10)
        self.processManager.running = [abt]

        context.loadedProcesses()

        self.assertFalse(context.rememberDetached())
        self.assertFalse(context.isDetached(abt))

    def testTheOptionIsOnByDefaultAndSavedStraightToDisk(self):
        context = self.contextWith()
        self.assertTrue(context.rememberDetached())
        context.beginEditSession()

        context.setRememberDetached(False)

        self.assertIs(False, self.store.stored["rememberDetached"])
        self.assertNotIn("profiles", self.store.stored)

    def testSavingTheProfilesKeepsTheRememberedWindowsAndTheOption(self):
        context = self.contextWith()
        context.setRememberDetached(False)
        context.detach(Process.composedOf(name="abt.exe", pid=10))

        context.setGaugeStyle("jdm")

        self.assertEqual({"abt.exe": 1}, self.store.stored["detachedWindows"])
        self.assertIs(False, self.store.stored["rememberDetached"])

    def testBrokenSavedMemoryIsIgnored(self):
        context = self.contextWith(stored={"detachedWindows": {"abt.exe": "many", "": 1, "x.exe": -2, "y.exe": 0}})
        self.processManager.running = [Process.composedOf(name="abt.exe", pid=10)]

        context.loadedProcesses()

        self.assertFalse(context.isDetached(Process.composedOf(name="abt.exe", pid=10)))

    # ── Window title ──────────────────────────────────────────────────────────

    def testTheTitleIsTheAppNameWhenNoProcessIsNamed(self):
        context = self.contextWith()

        self.assertEqual("GDI Monitor", context.windowTitleFor([]))
        self.assertEqual("GDI Monitor", context.windowTitleFor([Process.composedOf(name="abt.exe", pid=10)]))

    def testAWindowWithOneNamedProcessIsTitledWithItsName(self):
        context = self.contextWith()
        named = Process.composedOf(name="abt.exe", pid=10)
        context.renameProcess(named, "Caja 1")

        self.assertEqual("Caja 1", context.windowTitleFor([named]))

    def testAWindowWithSeveralProcessesKeepsTheAppName(self):
        context = self.contextWith()
        first, second = Process.composedOf(name="abt.exe", pid=10), Process.composedOf(name="abt.exe", pid=11)
        context.renameProcess(first, "Caja 1")

        self.assertEqual("GDI Monitor", context.windowTitleFor([first, second]))

    def testTheNameOfAProcessThatIsNoLongerRunningIsForgotten(self):
        context = self.contextWith()
        gone = Process.composedOf(name="abt.exe", pid=10)
        self.processManager.running = [gone]
        context.loadedProcesses()
        context.renameProcess(gone, "Caja 1")

        self.processManager.running = []
        context.loadedProcesses()

        self.assertEqual("abt.exe", context.displayNameFor(gone))
        self.assertEqual("Caja 1", context.suggestedNameFor(gone))

    # ── Delegation ────────────────────────────────────────────────────────────

    def testLoadsTheProcessesNamedInTheEnvironment(self):
        context = self.contextWith(PROCESS_NAMES="abt,bell")

        context.loadedProcesses()

        self.assertEqual(["abt", "bell"], self.processManager.namesAsked)

    def testPublishesEventsThroughTheNotifier(self):
        context = self.contextWith()

        context.publish("an event")

        self.assertEqual(["an event"], self.notifier.published)

    def testThresholdsComeFromTheEnvironmentAndNotFromTheProfile(self):
        context = self.contextWith(GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000")

        self.assertEqual(8000, context.gdiWarnThreshold())
        self.assertEqual(9000, context.gdiCriticalThreshold())

    # ── Zones ─────────────────────────────────────────────────────────────────

    def testZonesStartFromTheEnvironment(self):
        zones = self.contextWith(GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000").zones()

        self.assertEqual((8000, 9000), (zones.warnThreshold, zones.criticalThreshold))

    def testAProfileSavedBeforeZonesExistedGetsTheEnvironmentZones(self):
        context = self.contextWith(
            stored={"profiles": {"Old": {"gaugeStyle": "jdm"}}},
            GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000",
        )

        self.assertEqual(8000, context.zones().warnThreshold)

    def testSavedZonesWinOverTheEnvironmentValueByValue(self):
        context = self.contextWith(
            stored={"profiles": {"Night": {"zones": {"warnColor": "#abcdef"}}}},
            GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000",
        )

        self.assertEqual("#abcdef", context.zones().warnColor)
        self.assertEqual(8000, context.zones().warnThreshold)

    def testChangedZonesAreSavedAsPlainValuesAndReloaded(self):
        context = self.contextWith()
        context.setZones(Zones(10, 20, "#111111", "#222222", "#333333"))

        json.dumps(self.store.stored)  # must be serializable, like the real file
        reloaded = ApplicationContext(
            processManager=self.processManager, configManager=ConfigManager(environment={}),
            notifier=self.notifier, settingsStore=self.store,
        )

        self.assertEqual(Zones(10, 20, "#111111", "#222222", "#333333"), reloaded.zones())

    def testZonesStayInTheProfileTheyWereChangedIn(self):
        context = self.contextWith()
        original = context.zones()
        context.createProfile("Night")
        context.setZones(Zones(10, 20, "#111111", "#222222", "#333333"))

        context.setActiveProfile("Default")

        self.assertEqual(original, context.zones())

    def testChangingZonesDoesNotChangeTheNotificationThreshold(self):
        context = self.contextWith(GDI_CRITICAL_THRESHOLD="9000")

        context.setZones(Zones(10, 20, "#111111", "#222222", "#333333"))

        self.assertEqual(9000, context.gdiCriticalThreshold())

    # ── Design ────────────────────────────────────────────────────────────────

    def testASavedDesignKeepsItsBezelAndTickColors(self):
        context = self.contextWith(stored={"profiles": {"Night": {"bezelLightColor": "#101010", "tickColor": "#202020"}}})

        self.assertEqual(("#101010", "auto", "#202020"),
                         (context.design().bezelLightColor, context.design().bezelDarkColor, context.design().tickColor))

    def testAReplacedDesignIsSavedInTheActiveProfile(self):
        context = self.contextWith()

        context.setDesign(context.design().replacing(bezelDarkColor="#303030", gaugeStyle="retro"))

        saved = self.store.stored["profiles"]["Default"]
        self.assertEqual(("#303030", "retro"), (saved["bezelDarkColor"], saved["gaugeStyle"]))
        self.assertEqual("retro", context.gaugeStyle())

    def testTheDefaultZonesIgnoreWhatTheProfileChangedAndComeFromTheEnvironment(self):
        context = self.contextWith(GDI_WARN_THRESHOLD="500", GDI_CRITICAL_THRESHOLD="900")

        context.setZones(Zones(10, 20, "#111111", "#222222", "#333333"))

        self.assertEqual(500, context.defaultZones().warnThreshold)
        self.assertEqual(900, context.defaultZones().criticalThreshold)

    def testEveryNewDesignValueSurvivesASaveAndReload(self):
        context = self.contextWith()
        changed = context.design().replacing(
            hubRingColor="#111111", labelText="Handles", showTicks=False, cardColor="#222222",
        )

        context.setDesign(changed)

        self.assertEqual(changed, self.reloadedFrom(self.store).design())

    def reloadedFrom(self, store):
        return ApplicationContext(
            processManager=RecordingProcessManager(), configManager=ConfigManager(environment={}),
            notifier=RecordingNotifier(), settingsStore=store,
        )


if __name__ == "__main__":
    unittest.main()
