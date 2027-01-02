# Roles in Claude Code

The rules, programs and records are the same as in every other host. This page shows which tool of Claude Code carries out each step.

## Install

In one step, with every Skill and all roles:

```text
/plugin install research-kingdom --marketplace CPYMSU/research-kingdom
```

With a Skill installed alone, write its roles once and again after every update:

```sh
python scripts/claude_agents.py write ~/.claude/agents/research-kingdom
python scripts/claude_agents.py check ~/.claude/agents/research-kingdom
```

New roles appear in the next session. From the plugin they carry its name in front, as in `research-kingdom:research_council`.

## Who sees what

A first reading is worth something only when the reader knows nothing but the manuscript.

- **The roles leave out the notes of the user.** Each file sets `omitClaudeMd: true`, so neither CLAUDE.md nor the memory index of the project enters its context. This needs Claude Code 2.1.271 or later. A general agent sees both.
- **Never use a fork for a first reading.** A fork inherits the whole conversation.
- **The prompt is the only other thing that they see.** Send the card and the path of the locked manuscript. Leave out hopes, scores, earlier reviews and your own opinion.
- **They report, and you save.** Copy each reply word for word into a file before you do anything else with it. `research_writer` and `research_language` alone can write files.

## A full assessment

Use the [central dispatcher](orchestration.md) with --host claude-code. Report the active child budget separately from planned work. Use fresh isolated sessions for all independent readings. Release or park sessions only when the host confirms capacity has returned. Keep the queue and peer files private.

| Step | Tool | Remark |
| --- | --- | --- |
| Lock the work | `institute_review.py plan` with `--benchmark` | Build a missing [benchmark](benchmark.md) first. |
| First readings | `Agent` only on a reservation for `research_council`, `research_creative_chair` and `research_quality_lead` | Give each a `name` such as `academic`. Its prompt is the card from `first-read-card`. |
| Specialists | `Agent`, as lanes become available | Each gets the manuscript and its own question, and none sees another reply. |
| Seal | `seal-first-read`, then `prepare-turn-2` | Set `host` to `claude-code` and `run_id` to the ID that the tool returned. |
| Second turn | `SendMessage` to the same `name` | The lead goes on in its own context. A new `Agent` call would be a new person. |
| Second reader | `Agent` with the role of the lead and another `model` | It gets the manuscript, the benchmark and the scoring pages. |
| Results | `seal`, `check`, `prepare-exchange` | The report opens with the verdict on the [system](system-thinking.md). |

If a lead has to go on after the session has ended, resume that session. If the session is lost, invalidate that lead’s first seal and redo the blind first turn in a fresh session. Preserve independently verified specialists and prepare a new handoff.

## A benchmark

`benchmark.py brief` writes one file for each of the three agents. Start `research_discipline` with `builder-1.md` and `research_originality` with `builder-2.md` within budget, on two different models. When both have answered, put the lists together and start a third agent with `challenger.md`. Open every source yourself before you accept an entry.
