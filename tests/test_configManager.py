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

    def testANumberThatIsNotANumberFallsBackToItsDefault(self):
        config = self.configuredWith(
            POLL_INTERVAL="10s", GDI_MAX="ten", GDI_WARN_THRESHOLD="", NOTIFICATION_COOLDOWN="1.5",
        )

        self.assertEqual(10, config.pollInterval())
        self.assertEqual(10000, config.gdiMax())
        self.assertEqual(100, config.gdiWarnThreshold())
        self.assertEqual(60, config.notificationCooldown())

    def testNumbersMayHaveSpacesAround(self):
        self.assertEqual(20, self.configuredWith(POLL_INTERVAL=" 20 ").pollInterval())

    def testTheScaleAndTheIntervalNeverGoBelowOne(self):
        for value in ("0", "-5"):
            with self.subTest(value=value):
                config = self.configuredWith(GDI_MAX=value, POLL_INTERVAL=value)

                self.assertEqual(1, config.gdiMax())
                self.assertEqual(1, config.pollInterval())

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

    def testZonesTakeTheirThresholdsFromTheEnvironment(self):
        zones = self.configuredWith(GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000").zones()

        self.assertEqual(8000, zones.warnThreshold)
        self.assertEqual(9000, zones.criticalThreshold)

    def testZonesHaveDistinctDefaultColors(self):
        zones = self.configuredWith().zones()

        self.assertEqual(3, len({zones.safeColor, zones.warnColor, zones.criticalColor}))

    def testZoneColorsCanBeConfigured(self):
        zones = self.configuredWith(
            GAUGE_ZONE_SAFE_COLOR="#111111", GAUGE_ZONE_WARN_COLOR="#222222", GAUGE_ZONE_CRITICAL_COLOR="#333333",
        ).zones()

        self.assertEqual(("#111111", "#222222", "#333333"), (zones.safeColor, zones.warnColor, zones.criticalColor))

    def testZonesWithSwappedThresholdsInTheEnvironmentAreOrdered(self):
        zones = self.configuredWith(GDI_WARN_THRESHOLD="900", GDI_CRITICAL_THRESHOLD="100").zones()

        self.assertEqual((100, 900), (zones.warnThreshold, zones.criticalThreshold))

    def testGaugeDesignGathersEveryVisualSettingFromTheEnvironment(self):
        design = self.configuredWith(
            GAUGE_STYLE="retro", NEEDLE_STYLE="slim", NEEDLE_THICKNESS="2", GAUGE_FONT_FAMILY="Consolas",
            GDI_WARN_THRESHOLD="8000", GDI_CRITICAL_THRESHOLD="9000",
        ).gaugeDesign()

        self.assertEqual(("retro", "slim", 2.0, "consolas"),
                         (design.gaugeStyle, design.needleStyle, design.needleThickness, design.fontFamily))
        self.assertEqual(8000, design.zones.warnThreshold)
        self.assertEqual("auto", design.dialColor)

    def testBezelAndTickColorsDefaultToTheStyleAndCanBeConfigured(self):
        defaults = self.configuredWith().gaugeDesign()
        configured = self.configuredWith(
            GAUGE_BEZEL_LIGHT_COLOR="#111111", GAUGE_BEZEL_DARK_COLOR="#222222", GAUGE_TICK_COLOR="#333333",
        ).gaugeDesign()

        self.assertEqual(("auto", "auto", "auto"), (defaults.bezelLightColor, defaults.bezelDarkColor, defaults.tickColor))
        self.assertEqual(("#111111", "#222222", "#333333"),
                         (configured.bezelLightColor, configured.bezelDarkColor, configured.tickColor))


if __name__ == "__main__":
    unittest.main()
