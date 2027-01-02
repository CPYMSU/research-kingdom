"""Turn the roles of this Skill into Claude Code agents. agents/*.toml stays the only source.

python scripts/claude_agents.py write DIR     one Markdown file per role, for example in ~/.claude/agents/research-kingdom
python scripts/claude_agents.py check DIR     stop when a file differs from its role, is missing or belongs to no role
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
READ = "Read, Grep, Glob, WebSearch, WebFetch"
# These roles recalculate a number or run one of the Skill's programs. They leave every source as it is.
CALCULATE = {"research_council", "research_quality_lead", "research_methods", "research_evidence", "research_visuals",
             "research_quality_findings", "research_creative_model", "research_creative_data"}
# These roles write into a new file once the author has authorized a revision.
WRITE = {"research_writer", "research_language"}
# This role answers from the manuscript alone, so it cannot look anything up.
PACKET = {p.stem for p in (SKILL / "agents").glob("research_discovery_*.toml")} - {"research_discovery_history"}
TEXT_ONLY = {"research_reader"} | PACKET
TOOLS = {"text": "Read, Grep, Glob", "read": READ, "calculate": READ + ", Bash", "write": READ + ", Bash, Write, Edit"}
START = ("Paths that begin with references/, assets/ or scripts/ belong to the Research Kingdom Skill. The assignment names its folder. "
         "Otherwise it is ${{CLAUDE_PLUGIN_ROOT}}/skills/research-kingdom, skills/research-kingdom in the repository, "
         "or research-kingdom under .claude/skills or ~/.claude/skills. {duty}\n\n")
DUTIES = {"text": "You read the manuscript and report. Return your report as your reply.",
          "read": "You read and report. Return your report as your reply.",
          "calculate": "You read, calculate and report. Work on copies in a new temporary folder, leave every source as it is and return your report as your reply.",
          "write": "Read and report by default. Write only into a new file, and only when the assignment says that the author has authorized it."}


def fields(text):
    """Read the three fields of a role file. Python before 3.11 has no TOML reader of its own."""
    found = re.fullmatch(r'name = (".*")\ndescription = (".*")\ndeveloper_instructions = \'\'\'\n(.*)\'\'\'\s*', text, re.S)
    if not found or "'''" in found[3]:
        raise ValueError("A role file holds name, description and developer_instructions in this order.")
    return json.loads(found[1]), json.loads(found[2]), found[3].strip()


def agent(path, name=None, skill="research-kingdom", start=START, more=""):
    """Return one agent file. A Skill that carries a copy of this one can name the role anew and add its own part."""
    role, description, instructions = fields(path.read_text(encoding="utf-8-sig"))
    kind = "write" if role in WRITE else "calculate" if role in CALCULATE else "text" if role in TEXT_ONLY else "read"
    if role in PACKET:
        tools, duty = "Read", "Read only the assigned input. Return your reply to the host."
    else:
        tools, duty = TOOLS[kind], DUTIES[kind]
    return (f"---\nname: {name or role}\ndescription: {description.rstrip('.')}. Assigned by the {skill} Skill.\n"
            f"tools: {tools}\nmodel: inherit\nomitClaudeMd: true\n---\n\n"
            + start.format(duty=duty) + instructions + "\n" + more)


def roles():
    """Return the text of each agent file under the name of its role."""
    files = {f"{path.stem}.md": agent(path) for path in sorted((SKILL / "agents").glob("*.toml"))}
    if not files or (CALCULATE | WRITE | TEXT_ONLY) - {name.removesuffix(".md") for name in files}:
        raise ValueError("The roles in agents/ and the lists in this program do not match.")
    return files


def write(folder):
    folder.mkdir(parents=True, exist_ok=True)
    stray = {path.name for path in folder.glob("*.md")} - set(roles())
    if stray:
        raise ValueError(f"{folder} also holds {', '.join(sorted(stray))}. Name a folder that belongs to this Skill alone.")
    for name, text in roles().items():
        (folder / name).write_text(text, encoding="utf-8", newline="\n")


def differences(folder):
    wanted = roles()
    found = {path.name: path.read_text(encoding="utf-8") for path in folder.glob("*.md")}
    return sorted(name for name in wanted.keys() | found.keys() if wanted.get(name) != found.get(name))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task", choices=("write", "check"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    folder = args.folder.expanduser()
    try:
        if args.task == "write":
            write(folder)
        wrong = differences(folder)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(roles())} roles in {folder}" if not wrong else "These files differ from their roles: " + ", ".join(wrong))
    return int(bool(wrong))


if __name__ == "__main__":
    sys.exit(main())
