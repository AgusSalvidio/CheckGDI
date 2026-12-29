import unittest

from src.core.process import Process
from src.ui.monitorWindow import MonitorWindow
from tests.testResources.applicationContextTestResource import applicationContextTestResource
from tests.testResources.screenTestResource import screenTestResource

ABT = Process.composedOf(name="abt.exe", pid=10, description="ABT")
BELL = Process.composedOf(name="bell.exe", pid=20, description="Bell")
PREVIEWS = ("Simulate values (automatic sweep)", "Lock to a fixed value")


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

    def startPreview(self, name):
        screenTestResource.button(self.window, "⚙").invoke()
        screenTestResource.button(self.window, "Testing").invoke()
        next(check for check in screenTestResource.shown(self.window, "Checkbutton") if check.cget("text") == name).invoke()

    def testClosingItGivesTheProcessBackToTheGroup(self):
        separate, = self.separateWindows()

        screenTestResource.close(separate)

        self.assertEqual([], self.separateWindows())
        self.assertFalse(self.context.isDetached(ABT))

    def testItStaysOpenDuringAPreview(self):
        for preview in PREVIEWS:
            with self.subTest(preview=preview):
                self.startPreview(preview)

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
                self.startPreview(preview)
                screenTestResource.close(self.separateWindows()[0])

                self.assertEqual([], self.separateWindows())
                self.assertFalse(self.context.isDetached(ABT))

                screenTestResource.button(self.window, "Cancel").invoke()
                screenTestResource.button(self.window, "⧉").invoke()

    def testItShowsAChangeOfItsOwnDesignDuringAPreview(self):
        self.context.setViewStyle("gauge")
        self.startPreview("Lock to a fixed value")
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


if __name__ == "__main__":
    unittest.main()
