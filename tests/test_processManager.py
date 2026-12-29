import unittest
from unittest.mock import patch

from src.core.processManager import ProcessManager


class RunningProcess:
    """What psutil.process_iter gives for one process: only the fields that were asked for, in `info`."""

    def __init__(self, pid, name):
        self.info = {"pid": pid, "name": name, "exe": None}


def processesNamed(names, running):
    with patch("src.core.processManager.psutil.process_iter", return_value=running):
        return [process.pid for process in ProcessManager().processesNamed(names)]


class ProcessesNamedTest(unittest.TestCase):
    def testFindsTheProcessesWhoseNameContainsAnyOfTheNamesIgnoringCase(self):
        running = [RunningProcess(1, "ABT.exe"), RunningProcess(2, "explorer.exe"), RunningProcess(3, "bell.exe")]

        self.assertEqual([1, 3], processesNamed(["abt", "Bell"], running))

    def testAProcessWithoutANameIsSkippedInsteadOfBreakingTheReading(self):
        running = [RunningProcess(1, None), RunningProcess(2, "abt.exe")]

        self.assertEqual([2], processesNamed(["abt"], running))


if __name__ == "__main__":
    unittest.main()
