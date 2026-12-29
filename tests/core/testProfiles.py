import unittest

from src.core.profiles import Profiles
from tests.testResources.designTestResource import designTestResource

DEFAULT = designTestResource.defaultDesign()
RETRO, ASTON = DEFAULT.replacing(gaugeStyle="retro"), DEFAULT.replacing(gaugeStyle="aston")


def profiles(active="Day", **designs):
    designs = designs or {"Day": RETRO, "Night": ASTON}
    return Profiles.fromSaved({"profiles": {name: d.toDict() for name, d in designs.items()}, "activeProfile": active},
                              DEFAULT)


class LoadingTest(unittest.TestCase):
    def testWithNothingSavedThereIsADefaultProfileWithTheDefaultDesign(self):
        loaded = Profiles.fromSaved({}, DEFAULT)

        self.assertEqual((["Default"], "Default", DEFAULT), (loaded.names(), loaded.active(), loaded.activeDesign()))

    def testASavedProfileGetsTheDefaultValueForWhatItDidNotSave(self):
        loaded = Profiles.fromSaved({"profiles": {"Day": {"gaugeStyle": "retro"}}}, DEFAULT)

        self.assertEqual(RETRO, loaded.activeDesign())

    def testASettingsFileFromBeforeProfilesBecomesTheDefaultProfile(self):
        loaded = Profiles.fromSaved({"gaugeStyle": "retro", "viewStyle": "round"}, DEFAULT)

        self.assertEqual((["Default"], RETRO), (loaded.names(), loaded.activeDesign()))

    def testAnActiveProfileThatDoesNotExistFallsBackToTheFirstOne(self):
        self.assertEqual("Day", profiles(active="Gone").active())

    def testWhatIsSavedLoadsBackTheSame(self):
        original = profiles(active="Night")

        loaded = Profiles.fromSaved({"profiles": original.toDict(), "activeProfile": original.active()}, DEFAULT)

        self.assertEqual((["Day", "Night"], "Night", ASTON), (loaded.names(), loaded.active(), loaded.activeDesign()))

    def testThereIsAlwaysAProfile(self):
        with self.assertRaises(ValueError):
            Profiles({}, "Day")


class SelectingTest(unittest.TestCase):
    def testSelectingAProfileMakesItsDesignTheActiveOne(self):
        day = profiles()

        self.assertTrue(day.select("Night"))
        self.assertEqual(("Night", ASTON), (day.active(), day.activeDesign()))

    def testSelectingTheActiveOrAMissingProfileChangesNothing(self):
        day = profiles()

        self.assertEqual((False, False), (day.select("Day"), day.select("Gone")))
        self.assertEqual("Day", day.active())

    def testAChangedDesignStaysInTheProfileItWasMadeIn(self):
        day = profiles()
        day.setActiveDesign(RETRO.replacing(needleColor="#ff0000"))

        day.select("Night")
        day.select("Day")

        self.assertEqual("#ff0000", day.activeDesign().needleColor)


class CreatingTest(unittest.TestCase):
    def testANewProfileCopiesTheActiveDesignAndBecomesActive(self):
        day = profiles()

        self.assertTrue(day.create("  Evening "))

        self.assertEqual((["Day", "Night", "Evening"], "Evening", RETRO), (day.names(), day.active(), day.activeDesign()))

    def testBlankAndRepeatedNamesAreIgnored(self):
        day = profiles()

        self.assertEqual((False, False), (day.create("  "), day.create("Night")))
        self.assertEqual((["Day", "Night"], "Day"), (day.names(), day.active()))


class RenamingTest(unittest.TestCase):
    def testRenamingKeepsThePositionTheDesignAndTheSelection(self):
        day = profiles()

        self.assertTrue(day.rename("Day", " Morning "))

        self.assertEqual((["Morning", "Night"], "Morning", RETRO), (day.names(), day.active(), day.activeDesign()))

    def testRenamingToABlankOrTakenNameOrAMissingProfileChangesNothing(self):
        day = profiles()

        self.assertEqual((False, False, False, False),
                         (day.rename("Day", " "), day.rename("Day", "Night"), day.rename("Day", "Day"),
                          day.rename("Gone", "Other")))
        self.assertEqual(["Day", "Night"], day.names())


class DeletingTest(unittest.TestCase):
    def testDeletingTheActiveProfileActivatesTheFirstOne(self):
        night = profiles(active="Night")

        self.assertTrue(night.delete("Night"))

        self.assertEqual((["Day"], "Day", RETRO), (night.names(), night.active(), night.activeDesign()))

    def testDeletingAnotherProfileKeepsTheSelection(self):
        day = profiles()

        day.delete("Night")

        self.assertEqual("Day", day.active())

    def testTheLastOrAMissingProfileIsNotDeleted(self):
        only = profiles(Day=RETRO)

        self.assertEqual((False, False), (only.delete("Day"), only.delete("Gone")))
        self.assertEqual(["Day"], only.names())


class CopyingTest(unittest.TestCase):
    def testACopyIsNotChangedByWhatIsDoneToTheOriginal(self):
        day = profiles()
        copy = day.copy()

        day.setActiveDesign(ASTON)
        day.create("Evening")
        day.rename("Night", "Late")

        self.assertEqual((["Day", "Night"], "Day", RETRO), (copy.names(), copy.active(), copy.activeDesign()))


if __name__ == "__main__":
    unittest.main()
