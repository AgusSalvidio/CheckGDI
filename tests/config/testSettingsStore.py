import os
import tempfile
import unittest

from src.config.settingsStore import SettingsStore


class SettingsStoreTest(unittest.TestCase):
    def setUp(self):
        self._directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._directory.cleanup)
        self.path = os.path.join(self._directory.name, "settings.json")

    def testLoadsNothingWhenFileDoesNotExist(self):
        self.assertEqual({}, SettingsStore(self.path).load())

    def testLoadsWhatWasSaved(self):
        store = SettingsStore(self.path)
        values = {"viewStyle": "gauge", "profiles": {"Default": {"needleThickness": 2.5}}}

        store.save(values)

        self.assertEqual(values, store.load())

    def testSavedValuesSurviveANewStoreOnTheSamePath(self):
        SettingsStore(self.path).save({"activeProfile": "Night"})

        self.assertEqual({"activeProfile": "Night"}, SettingsStore(self.path).load())

    def testLoadsNothingWhenFileIsNotValidJson(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{not json")

        self.assertEqual({}, SettingsStore(self.path).load())

    def testSavingOverwritesPreviousValues(self):
        store = SettingsStore(self.path)
        store.save({"viewStyle": "bars"})

        store.save({"viewStyle": "gauge"})

        self.assertEqual({"viewStyle": "gauge"}, store.load())

    def testASaveThatFailsHalfWayKeepsWhatWasSavedBefore(self):
        store = SettingsStore(self.path)
        store.save({"viewStyle": "gauge", "profiles": {"Night": {}}})

        with self.assertRaises(TypeError):
            store.save({"viewStyle": "bars", "profiles": object()})

        self.assertEqual({"viewStyle": "gauge", "profiles": {"Night": {}}}, store.load())
        self.assertEqual(["settings.json"], os.listdir(self._directory.name))

    def testSavingToAnUnwritablePathDoesNotRaise(self):
        missingDirectory = os.path.join(self._directory.name, "missing", "settings.json")

        SettingsStore(missingDirectory).save({"viewStyle": "gauge"})

        self.assertEqual({}, SettingsStore(missingDirectory).load())


if __name__ == "__main__":
    unittest.main()
