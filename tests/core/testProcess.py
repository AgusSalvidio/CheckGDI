import unittest

from src.core.process import Process


class SimulatedProcessTest(unittest.TestCase):
    def testIsNamedDemoWithPidZero(self):
        process = Process.simulated()

        self.assertEqual("demo.exe", process.name)
        self.assertEqual(0, process.pid)

    def testDisplaysAsSimulatedPreview(self):
        self.assertEqual("Preview (simulated)", Process.simulated().displayName())

    def testKnowsItIsSimulated(self):
        self.assertTrue(Process.simulated().isSimulated())

    def testARealProcessIsNotSimulatedEvenWithTheSameName(self):
        self.assertFalse(Process.composedOf(name="demo.exe", pid=0).isSimulated())


if __name__ == "__main__":
    unittest.main()
