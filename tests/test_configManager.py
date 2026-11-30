import unittest

from src.config.configManager import ConfigManager, NEEDLE_THICKNESS_MIN, NEEDLE_THICKNESS_MAX


class ConfigManagerTest(unittest.TestCase):
    def configuredWith(self, **environment):
        return ConfigManager(environment=environment)

    def testUsesDefaultsWhenNothingIsConfigured(self):
        config = self.configuredWith()

        self.assertEqual(100, config.gdiWarnThreshold())
        self.assertEqual(300, config.gdiCriticalThreshold())
        self.assertEqual(10000, config.gdiMax())
        self.assertEqual(10, config.pollInterval())
        self.assertEqual(60, config.notificationCooldown())
        self.assertEqual(["abt"], config.processNames())

    def testReadsThresholdsFromTheEnvironment(self):
        config = self.configuredWith(GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000", GDI_MAX="10000")

        self.assertEqual(8000, config.gdiWarnThreshold())
        self.assertEqual(9000, config.gdiCriticalThreshold())

    def testProcessNamesAreTrimmedAndEmptyOnesDropped(self):
        config = self.configuredWith(PROCESS_NAMES=" abt , hyperspace ,, bell ")

        self.assertEqual(["abt", "hyperspace", "bell"], config.processNames())

    def testBooleansAreTrueOnlyForTheWordTrue(self):
        self.assertTrue(self.configuredWith(NOTIFICATION_ENABLED=" TRUE ").notificationEnabled())
        self.assertFalse(self.configuredWith(NOTIFICATION_ENABLED="yes").notificationEnabled())
        self.assertTrue(self.configuredWith().notificationEnabled())

    def testTextSettingsAreLowercased(self):
        config = self.configuredWith(GAUGE_STYLE=" Retro ", NEEDLE_COLOR="#FF6600")

        self.assertEqual("retro", config.gaugeStyle())
        self.assertEqual("#ff6600", config.needleColor())

    def testTextSettingsDefaultToAuto(self):
        config = self.configuredWith()

        self.assertEqual("auto", config.needleColor())
        self.assertEqual("auto", config.fontFamily())
        self.assertEqual("multicolor", config.zoneMode())

    def testNeedleThicknessIsKeptWithinItsLimits(self):
        self.assertEqual(NEEDLE_THICKNESS_MAX, self.configuredWith(NEEDLE_THICKNESS="99").needleThickness())
        self.assertEqual(NEEDLE_THICKNESS_MIN, self.configuredWith(NEEDLE_THICKNESS="0.01").needleThickness())

    def testInvalidNeedleThicknessFallsBackToDefault(self):
        self.assertEqual(1.0, self.configuredWith(NEEDLE_THICKNESS="thick").needleThickness())


if __name__ == "__main__":
    unittest.main()
