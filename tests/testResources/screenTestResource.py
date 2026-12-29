import tkinter as tk
import unittest


class ScreenTestResource:
    """Uses a real window through what it shows: its buttons, fields and menus."""

    # ====================== ACCESSING ====================== #

    def windowFor(self, test: unittest.TestCase, create=tk.Tk):
        """The window `create` makes, closed when the test ends. Without a display the test is skipped."""
        try:
            window = create()
        except tk.TclError:
            test.skipTest("needs a display")
        test.addCleanup(self.close, window)
        return window

    # ====================== READING ====================== #

    def shown(self, parent: tk.Misc, widgetClass: str) -> list:
        """Every widget of the class that is on screen inside the parent, in order."""
        parent.update()
        return self._mapped(parent, widgetClass)

    def button(self, parent: tk.Misc, text: str) -> tk.Button:
        """The first button on screen with that text."""
        return next(button for button in self.shown(parent, "Button") if button.cget("text") == text)

    def _mapped(self, parent: tk.Misc, widgetClass: str) -> list:
        found = []
        for child in parent.winfo_children():
            if child.winfo_class() == widgetClass and child.winfo_ismapped():
                found.append(child)
            found += self._mapped(child, widgetClass)
        return found

    # ====================== USING ====================== #

    def pick(self, parent: tk.Misc, label: str, menuIndex: int = 0) -> None:
        """Picks an option of one of the dropdowns on screen."""
        menu = self.shown(parent, "Menubutton")[menuIndex]
        menu.nametowidget(menu.cget("menu")).invoke(label)
        parent.update()

    def close(self, window: tk.Wm) -> None:
        """What the X of the title bar does."""
        onClose = window.protocol("WM_DELETE_WINDOW")
        if onClose:
            window.tk.call(onClose)
        else:
            window.destroy()


screenTestResource = ScreenTestResource()
