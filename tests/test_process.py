import unittest

from src.core.process import Process


class SimulatedProcessTest(unittest.TestCase):
    def testIsNamedDemoWithPidZero(self):
        process = Process.simulated()

        self.assertEqual("demo.exe", process.name)
        self.assertEqual(0, process.pid)

    def testDisplaysAsSimulatedPreview(self):
        self.assertEqual("Vista previa (simulado)", Process.simulated().displayName())


if __name__ == "__main__":
    unittest.main()
