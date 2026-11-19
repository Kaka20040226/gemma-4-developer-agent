"""Regression tests for the ZIP builder and archive boundary checks."""

import shutil
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import build_submission
from validate_submission import validate


class SubmissionTests(unittest.TestCase):
    def test_real_bundles_build_reproducibly_without_modifying_existing_zip(self):
        existing = ROOT / "submissions/baseline_v6/submission.zip"
        before = existing.read_bytes() if existing.exists() else None
        with tempfile.TemporaryDirectory() as temporary:
            for version in build_submission.VERSIONS:
                output = Path(temporary) / f"{version}.zip"
                build_submission.build(version, output)
                bundle = version if version == "starter_v1" else f"baseline_{version}"
                source = ROOT / "agent" / bundle
                expected = {p.relative_to(source).as_posix(): p.read_bytes()
                            for p in source.rglob("*") if p.is_file()}
                with zipfile.ZipFile(output) as archive:
                    self.assertEqual({name: archive.read(name) for name in archive.namelist()}, expected)
                first = output.read_bytes()
                with self.assertRaises(FileExistsError):
                    build_submission.build(version, output)
                build_submission.build(version, output, force=True)
                self.assertEqual(output.read_bytes(), first)
        if before is not None:
            self.assertEqual(existing.read_bytes(), before)

    def test_duplicate_members_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "duplicate.zip"
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(output, "w") as archive:
                    archive.writestr("agent.yaml", "{}")
                    archive.writestr("agent.yaml", "{}")
            with self.assertRaisesRegex(ValueError, "Duplicate archive paths"):
                validate(output)

    def test_missing_and_escaping_includes_are_rejected(self):
        for reference in ("missing.md", "../outside.md", "/absolute.md", r"prompts\\system.md"):
            with self.subTest(reference=reference), tempfile.TemporaryDirectory() as temporary:
                output = Path(temporary) / "invalid.zip"
                with zipfile.ZipFile(output, "w") as archive:
                    archive.writestr("agent.yaml", (
                        "model: gemma-4-31b-it-qat-w4a16-ct\n"
                        f"instruction: !include {reference}\ntools: [run_command]\n"
                    ))
                with self.assertRaisesRegex(ValueError, "include|Include"):
                    validate(output)

    def test_builder_ignores_noise_and_rejects_unknown_files_and_links(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "agent/baseline_v6"
            shutil.copytree(ROOT / "agent/baseline_v6", source)
            (source / ".DS_Store").write_text("noise")
            (source / "__pycache__").mkdir()
            (source / "__pycache__/cache.pyc").write_bytes(b"noise")
            output = root / "submission.zip"
            with patch.object(build_submission, "ROOT", root):
                build_submission.build(output=output)
                with zipfile.ZipFile(output) as archive:
                    self.assertEqual(len(archive.namelist()), 4)
                unknown = source / "access_token"
                unknown.write_text("not a real token")
                with self.assertRaisesRegex(ValueError, "Unexpected bundle file"):
                    build_submission.build(output=root / "unknown.zip")
                unknown.unlink()
                (source / "prompts/linked.md").symlink_to(source / "prompts/system.md")
                with self.assertRaisesRegex(ValueError, "Symlink"):
                    build_submission.build(output=root / "linked.zip")


if __name__ == "__main__":
    unittest.main()
