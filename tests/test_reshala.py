"""Integration checks against pinned GitHub archives and isolated projects."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
INSTALL = ROOT / "skills/reshala/install.py"
EXTERNAL = set("grilling prototype wayfinder research brainstorming verification-before-completion analytics emails free-tools opportunity-solution-tree prioritize-assumptions strategy-red-team pre-mortem".split())
NAMES = EXTERNAL | {"reshala", "reshala-root-cause-analysis"}


class Install(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / "проект с пробелами"
        self.project.mkdir()
        self.skills = self.project / ".agents/skills"

    def invoke(self, *args, success=True, offline=False):
        import os
        env = dict(os.environ)
        if offline:
            env.update(https_proxy="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1",
                       no_proxy="", NO_PROXY="")
        p = subprocess.run([sys.executable, str(INSTALL), *args], cwd=self.project, env=env,
                           capture_output=True, text=True, timeout=100)
        self.assertEqual(p.returncode == 0, success, p.stderr + p.stdout)
        return p.stdout+p.stderr

    def test_plan(self):
        output=self.invoke("--plan", offline=True)
        for name in NAMES | {"mattpocock/skills","obra/superpowers","phuryn/pm-skills","coreyhaines31/marketingskills"}:
            self.assertIn(name, output)
        self.assertFalse(self.skills.exists())

    def test_existing_skill_and_failed_download(self):
        skill=self.skills/'grilling'/'SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: grilling\ndescription: Custom\n---\nMy edition")
        self.assertIn("сохранить", self.invoke("--plan"))
        self.invoke(success=False,offline=True)
        self.assertEqual(list(self.skills.iterdir()),[skill.parent])
        self.assertIn("Своих версий 1",self.invoke())
        self.assertTrue(skill.read_text().endswith("My edition"))

    def test_protect_existing_reshala(self):
        skill=self.skills/'reshala'/'SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_text("my edition")
        self.assertIn("конфликт",self.invoke(success=False,offline=True))
        self.assertEqual(list(self.skills.iterdir()),[skill.parent])
        self.assertEqual(skill.read_text(),"my edition")

    def test_body_is_not_metadata(self):
        skill=self.skills/'grilling'/'SKILL.md'
        skill.parent.mkdir(parents=True)
        skill.write_text("# An example\nname: grilling\n")
        self.assertIn("конфликт",self.invoke(success=False,offline=True))

    def test_install_and_repeat(self):
        self.assertIn("15/15", self.invoke())
        self.assertEqual({f.name for f in self.skills.iterdir()},NAMES)
        for name in NAMES:
            self.assertIn("name: "+name, (self.skills/name/"SKILL.md").read_text())
        lock=json.loads((INSTALL.parent/'dependencies.json').read_text())
        for g in lock.values():
            for name,spec in g["skills"].items():
                base=self.skills/name
                self.assertEqual(hashlib.sha256((base/'SKILL.md').read_bytes()).hexdigest(),spec['files']['SKILL.md'])
                self.assertIn("allow_implicit_invocation: false", (base/'agents/openai.yaml').read_text())
        self.assertTrue((self.skills/"brainstorming/scripts/server.cjs").is_file())
        self.assertTrue((self.skills/"prototype/UI.md").is_file())
        self.assertTrue((self.skills/"reshala/demo/funnel.csv").is_file())
        self.assertIn("15/15",self.invoke("--check",offline=True))
        self.assertIn("Добавлено 0", self.invoke(offline=True))
        installed = self.skills/"reshala/install.py"
        guide = self.skills/"reshala/references/grilling.md"
        saved = guide.read_bytes()
        guide.unlink()
        run = subprocess.run([sys.executable, str(installed), "--check"],cwd=self.project,capture_output=True,text=True)
        self.assertNotEqual(run.returncode,0)
        guide.write_bytes(saved)
        (self.skills/"prototype/UI.md").unlink()
        self.assertIn("конфликт",self.invoke("--check",success=False,offline=True))

if __name__ == "__main__":
    unittest.main()
