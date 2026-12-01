# Research Kingdom

[繁體中文](README.zh-Hant.md) · [Worked example](examples/README.md) · [Contributing](CONTRIBUTING.md)

**Build a research portfolio you can govern by evidence.** Research Kingdom is a Codex Skill and seven specialist agents for researchers, students, and labs. Review a manuscript, identify its original contribution, keep track of submissions, and assign responsibility for the next research decision.

The project invites researchers in every discipline to test the rubric against their actual methods and contribute better examples. The kingdom is a metaphor for responsibility and open seats. Institutions and teams can name roles in their own terms.

## Try it in Codex

```sh
git clone https://github.com/CPYMSU/research-kingdom.git
cd research-kingdom
```

Open this checkout as a workspace in Codex and start a new session. Try the bundled example with this prompt.

> Use $research-kingdom to review examples/rain-garden-study.md. Use the originality and evidence agents to identify the closest supplied prior work and check the results table. Give me the scores, cited locations, and the checks still needed.

For an existing research workspace, copy `.agents/skills/research-kingdom/` and the relevant TOML files from `.codex/agents/` into the same locations in that workspace. Keep private manuscripts and records in a private workspace. Agent delegation uses the host's existing tools and permissions. The skill also works as a single-agent workflow. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

## What it reviews

- **Manuscripts and theses.** Separate the core idea, originality, significance, evidence, methods, and scientific displays. Include a precise source for each scored dimension.
- **Verification.** Track which materials were checked, which claims are supported, and which gates require more evidence. Compare revisions against the same rubric.
- **Portfolios.** Deduplicate manuscripts by stable work ID. Keep submissions, acceptance, online-first publication, and issue publication in their own categories. Record candidate seats and approved appointments independently.
- **Disciplines.** Start with profiles for formal work, experimental science, quantitative social science, engineering and computing, interpretive and qualitative work, or evidence synthesis.

| Agent | Focus |
|---|---|
| `research_question` | Question, core claim and significance |
| `research_originality` | Closest prior work and the contribution it leaves open |
| `research_methods` | Design, assumptions, derivations and alternative explanations |
| `research_evidence` | Sources, claim support, integrity gates and verification depth |
| `research_visuals` | Direct inspection of figures, tables and other displays |
| `research_publication` | Verified publication stages, versions and duplicates |
| `research_council` | Research responsibilities, nominations and open seats |

## Run the local audit

The Python helper calculates from evidence records you supply. Python 3.10+ is sufficient.

```sh
python .agents/skills/research-kingdom/scripts/audit.py review examples/rain-garden-review.json
python .agents/skills/research-kingdom/scripts/audit.py portfolio examples/rain-garden-portfolio.json
```

[Rubric](.agents/skills/research-kingdom/references/rubric.md) · [Discipline profiles](.agents/skills/research-kingdom/references/discipline-profiles.md) · [Record format](.agents/skills/research-kingdom/references/records.md) · [Governance](.agents/skills/research-kingdom/references/governance.md)

## Bonfire BIU integration

Create a private kingdom from the terminal and open its personal page in Bonfirework.

```sh
python .agents/skills/research-kingdom/scripts/biu_quickstart.py "My Research Kingdom" --open
```

Add `--register` for a new BIU account or `--rubric path/to/rubric.json` for a custom assessment system. The broader API for teams and manuscript reviews remains a draft. [Quickstart and API contract](api/README.md)

## Contribute

Use an issue or pull request to share a field-specific rubric, a correction to an evaluation rule, or a small worked example. Tell us what counts as evidence in your discipline and give a case where applying another field's assumptions would distort the assessment. Use synthetic, public, or explicitly licensed materials. [Contribution guide](CONTRIBUTING.md) · [MIT license](LICENSE)
