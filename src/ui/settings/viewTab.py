from src.ui.settings.settingsTab import SettingsTab
from src.ui.widgets import addCheckRow, addDropdown


class ViewTab(SettingsTab):
    label = "View"

    def build(self, parent):
        self._addTitle(parent, "View")
        views = (("bars", "Bars"), ("gauge", "Gauge (RPM)"))
        addDropdown(parent, self._context.viewStyle(), views, self._pickView)
        addCheckRow(
            parent, "Remember separate windows on start", self._context.rememberDetached,
            self._context.setRememberDetached, lambda: None,
        )

    def _pickView(self, view: str) -> None:
        self._context.setViewStyle(view)
        self._onChange()
