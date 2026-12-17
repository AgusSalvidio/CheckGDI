import sys

from src.core.processManager import ProcessManager
from src.core.simulatedProcessManager import SimulatedProcessManager


def processManagerFor(platform: str = sys.platform):
    """The real processes on Windows; simulated ones anywhere else, where there is no GDI to read."""
    return ProcessManager() if platform == "win32" else SimulatedProcessManager()
