import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "skills" / "commander" / "scripts" / "sessions.py"


class SessionsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.config = self.home / "config"
        # HOME and USERPROFILE keep the tests away from the real nicknames file.
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        CLAUDE_CONFIG_DIR=str(self.config))

    def run_script(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args], env=self.env,
                              capture_output=True, encoding="utf-8")

    def add_session(self):
        (self.config / "sessions").mkdir(parents=True)
        (self.config / "sessions" / "1.json").write_text(json.dumps(
            {"name": "Paper draft", "status": "idle", "cwd": str(self.home), "sessionId": "abc"}),
            encoding="utf-8")
        log = self.config / "projects" / "p"
        log.mkdir(parents=True)
        lines = [
            {"type": "user", "cwd": str(self.home), "message": {"content": "shorten it"}},
            {"type": "user", "isMeta": True, "message": {"content": "hidden"}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use"}, {"type": "text", "text": "done ✓"}]}},
        ]
        (log / "abc.jsonl").write_text(
            "not json\n" + "".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")

    def test_list(self):
        self.add_session()
        self.assertEqual(self.run_script().stdout, f"Paper draft | idle | {self.home}\n")

    def test_read(self):
        self.add_session()
        out = self.run_script("read", "paper").stdout
        self.assertIn("[user] shorten it", out)
        self.assertIn("[assistant] done ✓", out)
        self.assertNotIn("hidden", out)

    def test_projects(self):
        self.add_session()
        self.assertIn(f"{self.home} | last used ", self.run_script("projects").stdout)

    def test_names(self):
        self.assertEqual(self.run_script("names").stdout, "no nicknames yet\n")
        self.run_script("names", "add", "side quest", "E:/game")
        self.assertEqual(self.run_script("names").stdout, "side quest = E:/game\n")
        self.run_script("names", "remove", "side quest")
        self.assertEqual(self.run_script("names").stdout, "no nicknames yet\n")

    def test_bad_arguments(self):
        for args in (["nonsense"], ["read"], ["names", "remove", "missing"]):
            self.assertNotEqual(self.run_script(*args).returncode, 0, args)


if __name__ == "__main__":
    unittest.main()
