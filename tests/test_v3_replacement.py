"""Exercise the actual recovery recipe embedded in the v3 instruction."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROMPT = (ROOT / 'agent/baseline_v3/prompts/system.md').read_text()
RECIPE = PROMPT.split("BEGIN SAFE REPLACEMENT\npython3 - <<'PY'\n", 1)[1].split('\nPY\nEND SAFE REPLACEMENT', 1)[0]


class ReplacementTests(unittest.TestCase):
    def run_recipe(self, original, old, new):
        code = RECIPE.replace("old = '''return left - right'''", 'old = ' + repr(old))
        code = code.replace("new = '''return left + right'''", 'new = ' + repr(new))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'pkg/module.py'
            path.parent.mkdir()
            path.write_text(original)
            result = subprocess.run(
                [sys.executable, '-c', code], cwd=directory, capture_output=True, text=True
            )
            return result, path.read_text()

    def test_unique_change_preserves_unrelated_content(self):
        before = '# preserve\ndef f(left, right):\n    return left - right\n'
        result, after = self.run_recipe(before, 'return left - right', 'return left + right')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(after, before.replace('left - right', 'left + right'))

    def test_ambiguous_match_does_not_write(self):
        before = 'x = 1\nx = 1\n'
        result, after = self.run_recipe(before, 'x = 1', 'x = 2')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(after, before)

    def test_syntax_error_does_not_write(self):
        before = 'x = 1\n'
        result, after = self.run_recipe(before, 'x = 1', 'x = (')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(after, before)

    def test_literal_backslashes_are_preserved(self):
        before = "value = r'\\n'\n"
        result, after = self.run_recipe(before, r"r'\n'", r"r'\t'")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(after, "value = r'\\t'\n")


if __name__ == '__main__':
    unittest.main()
