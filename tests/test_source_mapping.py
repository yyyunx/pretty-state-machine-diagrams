from pathlib import Path
import subprocess
from unittest import TestCase


class SourceMapTests(TestCase):
    def test_mapping_contract(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(["node", "--test", "tests/source_map.test.cjs"],
                                cwd=root, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
