"""Run the comparison reader's navigation regression in the JS runtime."""

import pathlib
import shutil
import subprocess
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


class ComparisonNavigationTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js is required for browser-script tests")
    def test_comparison_reader_navigation(self):
        subprocess.run(
            ["node", "--test", "tests/comparison_navigation.test.js"],
            cwd=ROOT,
            check=True,
        )
