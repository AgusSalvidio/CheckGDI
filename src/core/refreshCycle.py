class RefreshCycle:
    """Runs each refresh of the monitor and makes sure another one follows, even when this one fails:
    a single bad reading or drawing must not freeze the window on its last value."""

    def __init__(self, refresh, schedule, showError, fallbackIntervalMs):
        # refresh() returns the milliseconds until the next refresh, or None for no other.
        self._refresh = refresh
        self._schedule = schedule
        self._showError = showError
        self._fallbackIntervalMs = fallbackIntervalMs

    def run(self) -> None:
        try:
            intervalMs = self._refresh()
        except Exception as error:
            self._showError(f"{type(error).__name__}: {error}")
            intervalMs = self._fallbackIntervalMs()
        if intervalMs is not None:
            self._schedule(intervalMs)
