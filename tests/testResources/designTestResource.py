from src.config.configManager import ConfigManager
from src.core.gaugeDesign import GaugeDesign


class DesignTestResource:
    # ====================== ACCESSING - DESIGNS ====================== #

    def defaultDesign(self) -> GaugeDesign:
        """The design of an empty .env: every value at its default."""
        return ConfigManager(environment={}).gaugeDesign()

    def designWith(self, **changes) -> GaugeDesign:
        """The default design with the given values changed."""
        return self.defaultDesign().replacing(**changes)


designTestResource = DesignTestResource()
