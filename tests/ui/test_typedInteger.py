import unittest

from src.ui.widgets import typedInteger


class TypedIntegerTest(unittest.TestCase):
    def testAWholeNumberIsReadAsItIsTyped(self):
        self.assertEqual(8, typedInteger("8"))
        self.assertEqual(8000, typedInteger("8000"))
        self.assertEqual(-3, typedInteger("-3"))

    def testSurroundingSpacesDoNotMatter(self):
        self.assertEqual(12, typedInteger(" 12 "))

    def testAFieldThatIsEmptyOrHalfWrittenHasNoNumberYet(self):
        for text in ("", " ", "-", "12a", "1.5", "1_000"):
            with self.subTest(text=text):
                self.assertIsNone(typedInteger(text))


if __name__ == "__main__":
    unittest.main()
