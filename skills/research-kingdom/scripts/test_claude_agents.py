"""The Claude Code version holds the same roles, the same Skills and the same version as the source."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import claude_agents

ROOT = claude_agents.SKILL.parents[1]
MANIFEST = ROOT / ".claude-plugin" / "plugin.json"


class ClaudeAgentTests(unittest.TestCase):
    def test_every_role_becomes_an_agent_with_its_own_words(self):
        files = claude_agents.roles()
        sources = sorted((claude_agents.SKILL / "agents").glob("*.toml"))
        self.assertEqual([path.stem + ".md" for path in sources], sorted(files))
        for path in sources:
            with self.subTest(role=path.stem):
                text = files[path.stem + ".md"]
                name, description, instructions = claude_agents.fields(path.read_text(encoding="utf-8-sig"))
                self.assertEqual(name, path.stem)
                self.assertTrue(text.endswith(instructions + "\n"))
                head = text.split("---\n")[1]
                self.assertIn(description.rstrip("."), head)
                self.assertIn("omitClaudeMd: true", head)
                tools = head.split("tools:")[1].splitlines()[0]
                self.assertEqual("Write" in tools, name in claude_agents.WRITE)
                self.assertEqual("Web" in tools, name not in claude_agents.TEXT_ONLY)
                if sys.version_info >= (3, 11):
                    import tomllib
                    role = tomllib.loads(path.read_text(encoding="utf-8-sig"))
                    self.assertEqual((role["name"], role["description"], role["developer_instructions"].strip()),
                                     (name, description, instructions))

    def test_another_skill_can_reuse_a_role(self):
        path = claude_agents.SKILL / "agents" / "research_reader.toml"
        text = claude_agents.agent(path, name="independent-reader", skill="econ-paper-review", start="Start. {duty}\n", more="More.\n")
        self.assertIn("name: independent-reader\n", text)
        self.assertIn("Assigned by the econ-paper-review Skill.", text)
        self.assertTrue(text.endswith(claude_agents.fields(path.read_text(encoding="utf-8-sig"))[2] + "\nMore.\n"))

    def test_write_and_check(self):
        program = [sys.executable, "-X", "utf8", str(claude_agents.SKILL / "scripts" / "claude_agents.py")]
        with TemporaryDirectory() as folder:
            agents = Path(folder) / "agents"
            self.assertEqual(subprocess.run([*program, "write", str(agents)], capture_output=True, check=False).returncode, 0)
            self.assertEqual(claude_agents.differences(agents), [])
            (agents / "research_reader.md").write_text("changed", encoding="utf-8")
            (agents / "my-own-agent.md").write_text("private", encoding="utf-8")
            self.assertEqual(claude_agents.differences(agents), ["my-own-agent.md", "research_reader.md"])
            found = subprocess.run([*program, "write", str(agents)], capture_output=True, text=True, encoding="utf-8", check=False)
            self.assertEqual(found.returncode, 2)
            self.assertIn("my-own-agent.md", found.stderr)
            self.assertEqual((agents / "my-own-agent.md").read_text(encoding="utf-8"), "private")

    @unittest.skipUnless(MANIFEST.is_file(), "The plugin files belong to the repository, not to a Skill installed alone.")
    def test_the_plugin_matches_the_skill(self):
        self.assertEqual(claude_agents.differences(ROOT / ".claude" / "agents"), [],
                         "Run `python skills/research-kingdom/scripts/claude_agents.py write .claude/agents`.")
        plugin = json.loads(MANIFEST.read_text(encoding="utf-8"))
        market = json.loads((MANIFEST.parent / "marketplace.json").read_text(encoding="utf-8"))
        version = re.search(r'^  version: "([0-9.]+)"$', (claude_agents.SKILL / "SKILL.md").read_text(encoding="utf-8"), re.M)[1]
        self.assertEqual([plugin["version"], market["plugins"][0]["version"]], [version, version])
        self.assertEqual(sorted(plugin["agents"]), [f"./.claude/agents/{name}" for name in sorted(claude_agents.roles())])
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])


if __name__ == "__main__":
    unittest.main()
