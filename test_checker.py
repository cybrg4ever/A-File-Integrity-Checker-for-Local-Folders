import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from evaluate import invoke


class CheckerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "data"
        self.folder.mkdir()
        self.baseline = self.folder.parent / "baseline.json"

    def rejected(self, action, path, message):
        result = invoke(action, self.folder, path, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)

    def test_existing_baseline_preserved(self):
        self.baseline.write_bytes(b"existing")
        self.rejected("save", self.baseline, "exist")
        self.assertEqual(self.baseline.read_bytes(), b"existing")

    def test_baseline_inside_folder(self):
        self.rejected("save", self.folder / "bad.json", "outside")

    def test_wrong_folder(self):
        self.baseline.write_text(json.dumps({"folder": "elsewhere", "files": {}}))
        self.rejected("check", self.baseline, "different folder")

    def test_invalid_digest(self):
        self.baseline.write_text(json.dumps({"folder": str(self.folder), "files": {"a": "short"}}))
        self.rejected("check", self.baseline, "digest")

    def test_malformed_json(self):
        self.baseline.write_bytes(b"{")
        self.rejected("check", self.baseline, "Could not complete")

    def test_subfolder_excluded(self):
        invoke("save", self.folder, self.baseline)
        nested = self.folder / "nested"
        nested.mkdir()
        (nested / "a").touch()
        self.assertEqual(invoke("check", self.folder, self.baseline).stdout.strip(), "No changes.")


if __name__ == "__main__":
    unittest.main()
