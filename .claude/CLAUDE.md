# Research Kingdom

Read [AGENTS.md](../AGENTS.md) for the active authority of each role. Use the [Research Kingdom Skill](../skills/research-kingdom/SKILL.md) to route assessment and committee work. In a requested committee task, use the `Agent` tool to assign the independent Chair, seven experts and Author Requirements Liaison. In a full assessment, assign the three institute leads and their specialists. The roles are in [agents](agents), and [Roles in Claude Code](../skills/research-kingdom/references/claude-code.md) shows how to run them. Follow the [committee handoff](../skills/research-kingdom/references/creative-committee.md).

Never edit the files in `agents` by hand. Change the role in `skills/research-kingdom/agents` and `.codex/agents`, then run `python skills/research-kingdom/scripts/claude_agents.py write .claude/agents`. Before a release run every test and `claude plugin validate . --strict`.
