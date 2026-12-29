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

    # ====================== USING ====================== #

    def change(self, context, **changes) -> None:
        """Changes some values of the design a context holds, as the Settings window does."""
        context.setDesign(context.design().replacing(**changes))


designTestResource = DesignTestResource()
