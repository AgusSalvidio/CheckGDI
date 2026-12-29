import unittest

from src.core.process import Process
from src.ui.monitorWindow import MonitorWindow
from tests.testResources.applicationContextTestResource import applicationContextTestResource
from tests.testResources.screenTestResource import screenTestResource

ABT = Process.composedOf(name="abt.exe", pid=10, description="ABT")
BELL = Process.composedOf(name="bell.exe", pid=20, description="Bell")
PREVIEWS = ("Simulate values (automatic sweep)", "Lock to a fixed value")


def startPreview(window, name):
    """Turns a preview on from the Settings of the main window, which stays open."""
    screenTestResource.button(window, "⚙").invoke()
    screenTestResource.button(window, "Testing").invoke()
    next(check for check in screenTestResource.shown(window, "Checkbutton") if check.cget("text") == name).invoke()


class SeparateWindowsTest(unittest.TestCase):
    """The main window on a real display, with one of its two processes in a window of its own."""

    def setUp(self):
        self.processManager = applicationContextTestResource.processManager()
        self.processManager.running = [ABT, BELL]
        self.context = applicationContextTestResource.contextWith(processManager=self.processManager)
        self.window = screenTestResource.windowFor(self, lambda: MonitorWindow(self.context))
        screenTestResource.button(self.window, "⧉").invoke()

    def separateWindows(self):
        return [window for window in screenTestResource.shown(self.window, "Toplevel") if window.title() == "ABT"]

    def textsOf(self, window):
        return [label.cget("text") for label in screenTestResource.shown(window, "Label")]

    def testClosingItGivesTheProcessBackToTheGroup(self):
        separate, = self.separateWindows()

        screenTestResource.close(separate)

        self.assertEqual([], self.separateWindows())
        self.assertFalse(self.context.isDetached(ABT))

    def testItStaysOpenDuringAPreview(self):
        for preview in PREVIEWS:
            with self.subTest(preview=preview):
                startPreview(self.window, preview)

                self.assertEqual(1, len(self.separateWindows()))
                screenTestResource.button(self.window, "Cancel").invoke()

    def testItShowsEachNewCount(self):
        self.assertIn("42", self.textsOf(self.separateWindows()[0]))

        self.processManager.gdiCount = 57
        # Saving the names, even with none changed, takes a new reading.
        screenTestResource.button(self.window, "✎").invoke()
        screenTestResource.button(self.window, "Save").invoke()

        self.assertIn("57", self.textsOf(self.separateWindows()[0]))

    def testItCanBeClosedDuringAPreview(self):
        for preview in PREVIEWS:
            with self.subTest(preview=preview):
                startPreview(self.window, preview)
                screenTestResource.close(self.separateWindows()[0])

                self.assertEqual([], self.separateWindows())
                self.assertFalse(self.context.isDetached(ABT))

                screenTestResource.button(self.window, "Cancel").invoke()
                screenTestResource.button(self.window, "⧉").invoke()

    def testItShowsAChangeOfItsOwnDesignDuringAPreview(self):
        self.context.setViewStyle("gauge")
        startPreview(self.window, "Lock to a fixed value")
        separate, = self.separateWindows()
        before = self.numbersOf(separate)
        screenTestResource.button(separate, "⚙").invoke()
        screenTestResource.button(separate, "Design").invoke()

        screenTestResource.pick(separate, "Digital")

        self.assertNotEqual(before, self.numbersOf(separate))

    def numbersOf(self, window):
        """Where the texts of its gauge are: every style puts them in other places."""
        canvas, = screenTestResource.shown(window, "Canvas")
        return [canvas.coords(item) for item in canvas.find_all() if canvas.type(item) == "text"]


class NamesDuringAPreviewTest(unittest.TestCase):
    """The names window while the main one shows the made-up process of a preview."""

    def setUp(self):
        self.store = applicationContextTestResource.settingsStore()
        processManager = applicationContextTestResource.processManager()
        processManager.running = [ABT]
        context = applicationContextTestResource.contextWith(settingsStore=self.store, processManager=processManager)
        self.window = screenTestResource.windowFor(self, lambda: MonitorWindow(context))

    def fieldsOfTheNamesWindow(self):
        screenTestResource.button(self.window, "✎").invoke()
        return screenTestResource.shown(self.window, "Entry")

    def testARunningProcessCanBeNamed(self):
        field, = self.fieldsOfTheNamesWindow()

        field.insert(0, "Caja 1")
        screenTestResource.button(self.window, "Save").invoke()

        self.assertEqual({"abt.exe": "Caja 1"}, self.store.stored["processLabels"])

    def testTheMadeUpProcessCannotBeNamed(self):
        for preview in PREVIEWS:
            with self.subTest(preview=preview):
                startPreview(self.window, preview)
                screenTestResource.button(self.window, "View").invoke()  # has no text fields of its own

                self.assertEqual([], self.fieldsOfTheNamesWindow())

                names = next(w for w in screenTestResource.shown(self.window, "Toplevel") if w.title() == "Names")
                names.destroy()
                screenTestResource.button(self.window, "Cancel").invoke()


if __name__ == "__main__":
    unittest.main()
