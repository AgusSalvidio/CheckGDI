import subprocess
import sys
import textwrap
import unittest

WITHOUT_PYWIN32 = textwrap.dedent("""
    import sys
    for module in ("win32api", "win32con", "win32gui"):
        sys.modules[module] = None  # makes `import <module>` raise ImportError

    from src.applicationContext import ApplicationContext
    print("imported")
""")


class WithoutPywin32Test(unittest.TestCase):
    def testApplicationContextCanBeImportedWithoutPywin32(self):
        result = subprocess.run(
            [sys.executable, "-c", WITHOUT_PYWIN32], capture_output=True, text=True,
        )

        self.assertEqual("imported", result.stdout.strip(), result.stderr)


if __name__ == "__main__":
    unittest.main()
