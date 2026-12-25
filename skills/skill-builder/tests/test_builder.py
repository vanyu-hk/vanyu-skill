import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_skill.py"
REPO = SCRIPT.parents[3]


class BuilderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.parent = Path(self.tmp.name)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    def init(self, name="demo", description="Analyze sample logs: errors and counts."):
        return self.run_cli("init", name, "--parent", self.parent, "--description", description)

    def finish(self):
        self.assertEqual(self.init().returncode, 0)
        root = self.parent / "demo"
        (root / "SKILL.md").write_text('---\nname: demo\ndescription: "Summarize logs: counts."\n---\n\nCount error lines.\n', encoding="utf-8")
        (root / "examples" / "README.md").write_text("One ERROR line yields count 1.\n", encoding="utf-8")
        return root

    def test_scaffold_and_draft_rejected(self):
        self.assertEqual(self.init().returncode, 0)
        root = self.parent / "demo"
        self.assertEqual({p.name for p in root.iterdir()}, {"SKILL.md", "examples"})
        result = self.run_cli("check", root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("unfinished", result.stderr)

    def test_no_overwrite(self):
        self.assertEqual(self.init().returncode, 0)
        file = self.parent / "demo" / "SKILL.md"
        before = file.read_bytes()
        self.assertEqual(self.init(description="different").returncode, 1)
        self.assertEqual(file.read_bytes(), before)

    def test_invalid_names(self):
        for name in ("../escape", "Uppercase", "two--hyphens", "a" * 65, "a/b", "con", "lpt1"):
            with self.subTest(name=name):
                self.assertEqual(self.init(name).returncode, 1)
        self.assertEqual(list(self.parent.iterdir()), [])

    def test_invalid_description(self):
        for description in ("", "line\nname: forged", "x" * 1025):
            with self.subTest(description=description):
                self.assertEqual(self.init(description=description).returncode, 1)
        self.assertEqual(list(self.parent.iterdir()), [])

    def test_successful_check(self):
        self.assertEqual(self.run_cli("check", self.finish()).returncode, 0)

    def test_wrong_name_and_missing_example(self):
        root = self.finish()
        p = root / "SKILL.md"
        p.write_text(p.read_text(encoding="utf-8").replace("name: demo", "name: other"), encoding="utf-8")
        (root / "examples" / "README.md").unlink()
        result = self.run_cli("check", root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("must match", result.stderr)
        self.assertIn("missing file", result.stderr)

    def test_no_execution(self):
        root = self.finish()
        (root / "scripts").mkdir()
        (root / "scripts" / "bad.py").write_text("raise RuntimeError('must never run')\n", encoding="utf-8")
        self.assertEqual(self.run_cli("check", root).returncode, 0)

    def test_symlinked_example_not_read(self):
        root = self.finish()
        example = root / "examples" / "README.md"
        example.unlink()
        target = self.parent / "outside.md"
        target.write_text("not part of the skill", encoding="utf-8")
        try:
            example.symlink_to(target)
        except OSError:
            self.skipTest("symlink creation is not permitted by this OS")
        result = self.run_cli("check", root)
        self.assertEqual(result.returncode, 1)
        self.assertIn("linked resource", result.stderr)

    def test_existing_route_skill(self):
        self.assertEqual(self.run_cli("check", REPO / "skills" / "vps-route-inspector").returncode, 0)

    def test_builder_self_check(self):
        self.assertEqual(self.run_cli("check", REPO / "skills" / "skill-builder").returncode, 0)


if __name__ == "__main__":
    unittest.main()
