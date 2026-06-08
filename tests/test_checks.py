from pathlib import Path
import tempfile
import unittest

from space_ready import check_space


README = """---
title: Example Space
emoji: microscope
colorFrom: blue
colorTo: purple
sdk: gradio
app_file: app.py
---

# Example Space
"""


class SpaceReadyTests(unittest.TestCase):
    def space(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "README.md").write_text(README, encoding="utf-8")
        (root / "app.py").write_text("print('space')\n", encoding="utf-8")
        (root / "requirements.txt").write_text("gradio==5.34.0\n", encoding="utf-8")
        (root / ".gitignore").write_text(".env\n__pycache__/\n", encoding="utf-8")
        return root

    def test_valid_space_passes_strict_checks(self) -> None:
        report = check_space(self.space())
        self.assertEqual(report.errors, 0)
        self.assertEqual(report.warnings, 0)

    def test_missing_app_file_is_an_error(self) -> None:
        root = self.space()
        (root / "app.py").unlink()
        codes = {item.code for item in check_space(root).findings}
        self.assertIn("app-file-not-found", codes)

    def test_secret_file_is_an_error(self) -> None:
        root = self.space()
        (root / ".env").write_text("TOKEN=example\n", encoding="utf-8")
        codes = {item.code for item in check_space(root).findings}
        self.assertIn("sensitive-file", codes)

    def test_unpinned_dependency_is_a_warning(self) -> None:
        root = self.space()
        (root / "requirements.txt").write_text("gradio>=5\n", encoding="utf-8")
        codes = {item.code for item in check_space(root).findings}
        self.assertIn("unpinned-dependency", codes)


if __name__ == "__main__":
    unittest.main()

