import unittest

from src.core.process import Process
from src.ui import cards
from tests.testResources.applicationContextTestResource import applicationContextTestResource
from tests.testResources.designTestResource import designTestResource

ABT = Process.composedOf(name="abt.exe", pid=10, description="ABT")
BELL = Process.composedOf(name="bell.exe", pid=20, description="Bell")


class CardLayoutTest(unittest.TestCase):
    def testStaysTheSameForTheSameProcesses(self):
        context = applicationContextTestResource.contextWith()

        self.assertEqual(cards.layoutOf(context, [ABT, BELL]), cards.layoutOf(context, [ABT, BELL]))

    def testChangesWhenTheProcessesChange(self):
        context = applicationContextTestResource.contextWith()

        self.assertNotEqual(cards.layoutOf(context, [ABT, BELL]), cards.layoutOf(context, [ABT]))

    def testChangesWhenAProcessIsRenamed(self):
        context = applicationContextTestResource.contextWith()
        before = cards.layoutOf(context, [ABT])

        context.renameProcess(ABT, "Billing")

        self.assertNotEqual(before, cards.layoutOf(context, [ABT]))

    def testChangesWhenTheDesignChanges(self):
        context = applicationContextTestResource.contextWith()
        before = cards.layoutOf(context, [ABT])

        designTestResource.change(context, gaugeStyle="retro")

        self.assertNotEqual(before, cards.layoutOf(context, [ABT]))

    def testChangesWhenTheViewChanges(self):
        context = applicationContextTestResource.contextWith({"VIEW_STYLE": "bars"})
        before = cards.layoutOf(context, [ABT])

        context.setViewStyle("gauge")

        self.assertNotEqual(before, cards.layoutOf(context, [ABT]))


if __name__ == "__main__":
    unittest.main()
