import tkinter as tk
import unittest

from src.ui.reusingCanvas import ReusingCanvas


class ReusingCanvasTest(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("needs a display")
        self.canvas = tk.Canvas(self.root)
        self.painter = ReusingCanvas.on(self.canvas)

    def tearDown(self):
        self.root.destroy()

    def picture(self, *texts, **textOptions):
        """A dial behind the texts and a needle in front of them, as a gauge draws them."""
        self.painter.begin()
        drawn = [self.painter.create_oval(0, 0, 100, 100, fill="#000000")]
        drawn += [self.painter.create_text(50, 20 * i, text=text, **textOptions) for i, text in enumerate(texts)]
        drawn.append(self.painter.create_line(50, 50, 90, 10, fill="#ff0000"))
        self.painter.end()
        return drawn

    def testKeepsTheTextItemsAndShowsTheNewTexts(self):
        first = self.picture("0", "GDI")

        second = self.picture("42", "GDI")

        self.assertEqual(first[1:3], second[1:3])
        self.assertEqual("42", self.canvas.itemcget(second[1], "text"))

    def testDrawsTheShapesAgain(self):
        first = self.picture("0")

        self.picture("1")

        self.assertEqual((), self.canvas.find_withtag(first[0]))
        self.assertEqual((), self.canvas.find_withtag(first[-1]))

    def testStacksTheItemsInTheOrderTheyWereDrawn(self):
        self.picture("0", "GDI")

        drawn = self.picture("1", "GDI")

        self.assertEqual(tuple(drawn), self.canvas.find_all())

    def testRemovesTheTextsTheNewPictureDoesNotHave(self):
        self.picture("0", "GDI", "x1000")

        drawn = self.picture("1")

        self.assertEqual(tuple(drawn), self.canvas.find_all())

    def testATextWithoutAnOptionItHadBeforeGetsTheDefault(self):
        self.picture("0", justify="center")

        drawn = self.picture("1")

        self.assertEqual("left", self.canvas.itemcget(drawn[1], "justify"))

    def testEachCanvasHasItsOwnPainter(self):
        self.assertIs(self.painter, ReusingCanvas.on(self.canvas))
        self.assertIsNot(self.painter, ReusingCanvas.on(tk.Canvas(self.root)))


if __name__ == "__main__":
    unittest.main()
