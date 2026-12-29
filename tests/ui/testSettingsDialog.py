import tkinter as tk
import unittest

from src.core.resultSources import ResultSources
from src.core.windowContext import WindowContext
from src.ui.settingsDialog import SettingsDialog
from tests.testResources.applicationContextTestResource import applicationContextTestResource

DESIGN_TABS = ["Design", "Needle", "Zones", "Scale & text", "Bars & LEDs", "Cards"]


class SettingsDialogTestCase(unittest.TestCase):
    """The Settings window on a real display, used through what it shows: its buttons, fields and menus."""

    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.addCleanup(self.root.destroy)
        self.changes = 0
        self.context = applicationContextTestResource.contextStyled("classic")
        self.context.setViewStyle("gauge")
        self.previews = ResultSources(lambda: [], lambda: 1000, lambda: 10000)
        self.dialog = SettingsDialog(self.root, self.context, self.countChange, self.previews)

    def countChange(self):
        self.changes += 1

    def openTab(self, name):
        if not self.dialog.isOpen():
            self.dialog.open()
        self.button(name).invoke()
        self.root.update()

    def shown(self, widgetClass, parent=None):
        """Every widget of the class that is on screen, in order."""
        found = []
        for child in (parent or self.root).winfo_children():
            if child.winfo_class() == widgetClass and child.winfo_ismapped():
                found.append(child)
            found += self.shown(widgetClass, child)
        return found

    def button(self, text):
        self.root.update()
        return next(button for button in self.shown("Button") if button.cget("text") == text)

    def texts(self):
        self.root.update()
        return [label.cget("text") for label in self.shown("Label")]

    def pick(self, menuIndex, label):
        self.root.update()
        menu = self.shown("Menubutton")[menuIndex]
        menu.nametowidget(menu.cget("menu")).invoke(label)
        self.root.update()

    def write(self, field, text):
        field.delete(0, "end")
        field.insert(0, text)


class TabsTest(SettingsDialogTestCase):
    def tabNames(self):
        self.root.update()
        return [button.cget("text") for button in self.shown("Button") if button.cget("anchor") == "w"]

    def testTheMainWindowHasEveryTab(self):
        self.dialog.open()

        self.assertEqual(["View", "Profiles", *DESIGN_TABS, "Testing"], self.tabNames())

    def testASeparateWindowOnlyHasTheTabsOfItsOwnDesign(self):
        self.dialog = SettingsDialog(self.root, WindowContext(self.context, self.context.design()), self.countChange)
        self.dialog.open()

        self.assertEqual(DESIGN_TABS, self.tabNames())

    def testTheGaugeTabsAreOnlyEnabledInTheGaugeView(self):
        self.openTab("View")
        self.pick(0, "Bars")
        enabled = [name for name in self.tabNames() if self.button(name).cget("state") == "normal"]
        self.assertEqual(["View", "Profiles", "Cards", "Testing"], enabled)

        self.pick(0, "Gauge (RPM)")

        self.assertEqual("normal", self.button("Design").cget("state"))
        self.assertEqual("gauge", self.context.viewStyle())

    def testChangingTheGaugeStyleKeepsTheWindowAndTheTab(self):
        self.openTab("Design")
        window = self.shown("Toplevel")

        self.pick(0, "Grand Prix")

        self.assertEqual("grandprix", self.context.gaugeStyle())
        self.assertEqual(window, self.shown("Toplevel"))
        self.assertIn("Tachometer design", self.texts())


class EditingTest(SettingsDialogTestCase):
    def testTheNeedleIsPickedByItsName(self):
        self.openTab("Needle")

        self.pick(0, "Tipped")

        self.assertEqual("tipped", self.context.needleStyle())
        self.assertGreater(self.changes, 0)

    def testTheZoneModeAndTheThresholdsApplyAsTheyAreSet(self):
        self.openTab("Zones")

        self.pick(0, "Mono")
        warn, critical = self.shown("Spinbox")
        self.write(critical, "7000")
        self.write(warn, "2500")

        self.assertEqual("mono", self.context.zoneMode())
        self.assertEqual((2500, 7000), (self.context.zones().warnThreshold, self.context.zones().criticalThreshold))

    def testTheLabelTextAppliesAsItIsTypedAndEmptyIsTheOneOfTheStyle(self):
        self.openTab("Scale & text")
        field, = self.shown("Entry")

        self.write(field, "Handles\\nx1000")
        self.assertEqual("Handles\nx1000", self.context.design().labelText)

        self.write(field, "")
        self.assertEqual("auto", self.context.design().labelText)

    def testAnElementCanBeHidden(self):
        self.openTab("Scale & text")

        next(check for check in self.shown("Checkbutton") if check.cget("text") == "Show numbers").invoke()

        self.assertIs(False, self.context.design().showNumbers)

    def testAutoGivesAColorBackToTheStyle(self):
        self.context.setDesign(self.context.design().replacing(dialColor="#123456"))
        self.openTab("Design")

        self.button("Auto").invoke()

        self.assertEqual("auto", self.context.dialColor())


class ProfilesTest(SettingsDialogTestCase):
    WARNING = "A profile with that name already exists"

    def setUp(self):
        super().setUp()
        self.first = self.context.activeProfile()
        self.openTab("Profiles")

    def create(self, name):
        self.write(self.shown("Entry")[1], name)
        self.button("Create").invoke()

    def rename(self, name):
        self.write(self.shown("Entry")[0], name)
        self.button("✎ Rename").invoke()

    def testANewProfileIsCreatedAndTheOldOneCanBePickedAgain(self):
        self.create("Second")
        self.assertEqual([self.first, "Second"], self.context.profileNames())
        self.assertEqual("Second", self.context.activeProfile())

        self.pick(0, self.first)

        self.assertEqual(self.first, self.context.activeProfile())

    def testTheActiveProfileIsRenamed(self):
        self.rename("Renamed")

        self.assertEqual(["Renamed"], self.context.profileNames())

    def testATakenNameIsRefusedWithAWarning(self):
        self.create(self.first)
        self.assertEqual(1, self.texts().count(self.WARNING))
        self.create("Second")
        self.assertNotIn(self.WARNING, self.texts())

        self.rename(self.first)

        self.assertIn(self.WARNING, self.texts())
        self.assertEqual([self.first, "Second"], self.context.profileNames())

    def testAnEmptyOrUnchangedNameDoesNothing(self):
        self.create("  ")
        self.rename(self.first)

        self.assertEqual([self.first], self.context.profileNames())
        self.assertNotIn(self.WARNING, self.texts())

    def testTheOnlyProfileCannotBeDeleted(self):
        self.assertEqual("disabled", self.button("Delete current profile").cget("state"))
        self.create("Second")

        self.button("Delete current profile").invoke()

        self.assertEqual([self.first], self.context.profileNames())


class TestingTabTest(SettingsDialogTestCase):
    def setUp(self):
        super().setUp()
        self.openTab("Testing")

    def testASweepCanBeSimulated(self):
        self.shown("Checkbutton")[0].invoke()

        self.assertTrue(self.previews.demoActive())

    def testTheCountCanBeLockedToAValue(self):
        self.shown("Checkbutton")[1].invoke()
        self.shown("Scale")[0].set(4320)
        self.root.update()

        self.assertEqual((True, 4320), self.previews.fixed())

    def testHoldingTheButtonRevsUp(self):
        hold = self.button("Hold to raise the GDI count")

        hold.event_generate("<ButtonPress-1>")

        self.assertTrue(self.previews.holdRevActive())


class ClosingTest(SettingsDialogTestCase):
    def setUp(self):
        super().setUp()
        self.openTab("Testing")
        self.shown("Checkbutton")[0].invoke()
        self.openTab("Needle")
        self.pick(0, "Line")

    def testSaveKeepsTheChangesAndStopsThePreviews(self):
        self.button("Save").invoke()

        self.assertEqual("line", self.context.needleStyle())
        self.assertFalse(self.previews.demoActive())
        self.assertFalse(self.dialog.isOpen())

    def testCancelUndoesTheChangesAndStopsThePreviews(self):
        self.button("Cancel").invoke()

        self.assertEqual("auto", self.context.needleStyle())
        self.assertFalse(self.previews.demoActive())
        self.assertFalse(self.dialog.isOpen())


if __name__ == "__main__":
    unittest.main()
