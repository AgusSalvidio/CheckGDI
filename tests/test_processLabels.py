import unittest

from src.core.process import Process
from src.core.processLabels import ProcessLabels


def process(pid, name="abt.exe", description=None):
    return Process.composedOf(name=name, pid=pid, description=description)


class ProcessLabelsTest(unittest.TestCase):
    def testAProcessHasNoNameUntilItIsRenamed(self):
        self.assertIsNone(ProcessLabels().nameFor(process(10)))

    def testRenamingNamesOnlyThatProcess(self):
        labels = ProcessLabels()

        labels.rename(process(10), "Caja 1")

        self.assertEqual("Caja 1", labels.nameFor(process(10)))
        self.assertIsNone(labels.nameFor(process(11)))

    def testTheNameIsTrimmed(self):
        labels = ProcessLabels()

        labels.rename(process(10), "  Caja 1 ")

        self.assertEqual("Caja 1", labels.nameFor(process(10)))

    def testABlankNameRemovesTheName(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")

        labels.rename(process(10), "   ")

        self.assertIsNone(labels.nameFor(process(10)))

    def testTheDisplayNameIsTheNameOrElseTheProcessOwn(self):
        labels = ProcessLabels()
        described = process(10, description="ABT Client")

        self.assertEqual("ABT Client", labels.displayNameFor(described))
        labels.rename(described, "Caja 1")
        self.assertEqual("Caja 1", labels.displayNameFor(described))


class SuggestionTest(unittest.TestCase):
    def testANewProcessWithTheSameExecutableGetsTheLastNameAsASuggestion(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")

        self.assertEqual("Caja 1", labels.suggestionFor(process(20)))
        self.assertIsNone(labels.nameFor(process(20)))

    def testNothingIsSuggestedForAnotherExecutable(self):
        labels = ProcessLabels()
        labels.rename(process(10, name="abt.exe"), "Caja 1")

        self.assertIsNone(labels.suggestionFor(process(20, name="other.exe")))

    def testNothingIsSuggestedToAProcessThatAlreadyHasAName(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")
        labels.rename(process(20), "Caja 2")

        self.assertIsNone(labels.suggestionFor(process(20)))

    def testTheSuggestionIsTheLastNameUsed(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")
        labels.rename(process(11), "Caja 2")

        self.assertEqual("Caja 2", labels.suggestionFor(process(20)))

    def testAcceptingTheSuggestionNamesTheProcess(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")

        labels.acceptSuggestion(process(20))

        self.assertEqual("Caja 1", labels.nameFor(process(20)))
        self.assertIsNone(labels.suggestionFor(process(20)))

    def testAcceptingWithoutASuggestionChangesNothing(self):
        labels = ProcessLabels()

        labels.acceptSuggestion(process(20))

        self.assertIsNone(labels.nameFor(process(20)))


class LifetimeTest(unittest.TestCase):
    def testTheNameOfAProcessThatIsGoneIsForgottenButItStaysAsASuggestion(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")

        labels.keepOnly([process(20)])

        self.assertIsNone(labels.nameFor(process(10)))
        self.assertEqual("Caja 1", labels.suggestionFor(process(20)))

    def testNamesOfProcessesThatAreStillAliveAreKept(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")

        labels.keepOnly([process(10), process(20)])

        self.assertEqual("Caja 1", labels.nameFor(process(10)))


class SavedLabelsTest(unittest.TestCase):
    def testOnlyTheLastNamePerExecutableIsSaved(self):
        labels = ProcessLabels()
        labels.rename(process(10), "Caja 1")
        labels.rename(process(11), "Caja 2")
        labels.rename(process(12, name="other.exe"), "Otro")

        self.assertEqual({"abt.exe": "Caja 2", "other.exe": "Otro"}, labels.toDict())

    def testSavedNamesComeBackAsSuggestions(self):
        restored = ProcessLabels.fromDict({"abt.exe": "Caja 1"})

        self.assertEqual("Caja 1", restored.suggestionFor(process(30)))
        self.assertIsNone(restored.nameFor(process(30)))

    def testBadSavedValuesAreIgnored(self):
        restored = ProcessLabels.fromDict({"abt.exe": 5, "": "x", "other.exe": "  "})

        self.assertEqual({}, restored.toDict())

    def testAMissingOrBrokenSavedValueGivesNoLabels(self):
        self.assertEqual({}, ProcessLabels.fromDict(None).toDict())
        self.assertEqual({}, ProcessLabels.fromDict(["x"]).toDict())


if __name__ == "__main__":
    unittest.main()
