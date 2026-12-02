# Research Kingdom

[Traditional Chinese](README.zh-Hant.md) · [Try a case](#the-first-case) · [Install](#install-the-skill) · [Author and research](#author-and-research) · [Discussions](https://github.com/CPYMSU/research-kingdom/discussions)

**Which claim survives peer review?** Research Kingdom gives your paper a council of specialist Codex agents. Follow each judgment back to the manuscript, figure, or prior work that supports it. Then use the findings to decide what to revise, verify, or submit. Created and maintained by Peiyuan Cai. [Author and research](#author-and-research)

[![Research Kingdom. Which claim survives peer review? An open-source research council by CPYMSU.](examples/council-challenge.png)](#the-first-case)

## The first case

You have a seat on the council. In this fictional study, a new rain-garden experiment recorded 14 litres less overflow over four paired runs. An earlier report describes the same routing rule. The new study's flowmeter calibration records are missing. Which claim can the authors keep today?

- **A.** We invented the routing rule.
- **B.** The routing rule yielded less recorded overflow on this bench apparatus.
- **C.** The routing rule reduces overflow in real storms.

<details>
<summary>Reveal the council's verdict</summary>

**B.** The table shows 34 L with the routing rule and 48 L with the fixed split. The earlier report describes the same rule and comparison. The bench tests leave field performance open, and the measurement check remains on hold until calibration and uncertainty are available.

[Read the evidence and the full review](examples/README.md) · [See the council's appointment decision](examples/governance-record.md#advisory-suggestion)

</details>

What is one claim your field sees too often, and what evidence would settle it? Bring a public or fictional case and help shape the next council challenge. [Join the discussion](https://github.com/CPYMSU/research-kingdom/discussions)

## When to use Research Kingdom

| Research task | What to provide | What you get |
| --- | --- | --- |
| Peer-review a manuscript or assess thesis defense readiness | Draft with figures and tables, plus the thesis abstract or slides when relevant | A core proposition, evidence locations, weighted scores, and unresolved checks |
| Review academic language and statement validity | An exact manuscript version and its core proposition | Passage-level findings, language scores, blocking defects, and any outstanding reader checks |
| Check the originality of a paper or compare draft revisions | The core claim and closest prior work, or two identified manuscript versions | A traceable comparison of prior results and new contributions, or a revision assessment on the same rubric |
| Calibrate a discipline-specific rubric | Discipline, jurisdiction, degree level and research type | Source-backed 0–5 anchors, external calibration and a proposal for council review and owner approval |
| Audit submissions and publication stages | Work IDs with versioned submission and publication records | Counts of unique works, verified stages and outstanding confirmations |

[Skill instructions](skills/research-kingdom/SKILL.md) · [Runnable example with expected findings](examples/README.md) · [Codex subagents](.codex/agents)

## Install the skill

```sh
npx skills add CPYMSU/research-kingdom --skill research-kingdom --agent codex
```

With GitHub CLI you can also install it using `gh skill install CPYMSU/research-kingdom research-kingdom --agent codex`.

### Try it in Codex

The installed Skill includes all specialist instructions. Ask it to evaluate a manuscript, thesis, passage, or portfolio. It assigns the relevant Agents, preserves their actual responses, and invokes the matching calculator. A full comprehension assessment uses a fresh, isolated Agent for each reader. A repository checkout also includes the worked example. [Agent review profiles and records](skills/research-kingdom/references/agent-reviews.md)

```sh
git clone https://github.com/CPYMSU/research-kingdom.git
cd research-kingdom
npx skills add . --skill research-kingdom --agent codex
```

Start a new Codex session and try the bundled example with this prompt.

> Use $research-kingdom to review examples/rain-garden-study.md. Use the originality and evidence agents to identify the closest supplied prior work and check the results table. Give me the scores, cited locations, and the checks still needed.

In an existing workspace, named roles can be registered in `.codex/agents/`. A Skill-only installation can supply the bundled definitions to separately launched general-purpose Agents. Keep private manuscripts and records in a private workspace. Agent delegation uses the host's existing tools and permissions. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

## What it reviews

- **Manuscripts and theses.** Open the review with one paragraph connecting the claim, method, evidence, mechanism, limits, and value. The audit records completeness for each part alongside the weighted rubric. [Core proposition rules](skills/research-kingdom/references/rubric.md#core-proposition-v22)
- **Academic language and argumentation.** The L assessment checks sentences, transitions, paragraphs, claims and chapters against the source text. L-V1.1 uses an independent Agent reader given only the locked manuscript and six fixed questions. A separate reviewer grades the answers. Passing requires at least 11/12 and full credit on every critical question. [Language review rules](skills/research-kingdom/references/language.md)
- **Statement validity.** V2.4 applies six checks to every sentence in the same review records. A confirmed false, unsupported, meaningless, or unnecessary statement blocks finalization at any language score. [Q audit rules](skills/research-kingdom/references/statement-validity.md)
- **Claim preservation and final review.** V2.5 adds an unweighted W-V1.0 gate alongside L and Q. A locked ledger states what the evidence allows and which useful conclusions the manuscript must preserve. The council traces required claims to their actual locations, checks the real-world implications and independent reader findings, and identifies any compressed or skipped reasoning. [W-V1.0](skills/research-kingdom/references/economic-narrative.md) · [Final review](skills/research-kingdom/references/final-review.md)
- **Economic Judgment & Scholarly Taste Committee.** A separate reviewer reads the paper before seeing earlier ratings, then checks technical findings and compares the contribution with up to three relevant research cases. V1.1 includes 20 prize years and eight qualitative directions. [Committee workflow](skills/research-kingdom/references/scholarly-taste.md) · [Nobel case library](skills/research-kingdom/references/nobel-calibration.md)
- **Verification.** Track which materials were checked, which claims are supported, and which gates require more evidence. Compare revisions against the same rubric.
- **Portfolios.** Deduplicate manuscripts by work ID and record submission stages. A strong overall score and relevant research can qualify a work for key-seat candidacy while the novelty threshold is still pending. Track submission-based rank and approved appointments independently. [Governance rules](skills/research-kingdom/references/governance.md)
- **Discipline-adaptive evaluation.** Use separate results for universal research quality, field contribution, and institution or venue readiness. Ask the discipline Agent to research a field and calibrate an optional 0–5 profile against external studies. The council and owner review the exact version before formal use. [Calibration workflow](skills/research-kingdom/references/discipline-calibration.md) · [World Economy 5.2.5 pilot](skills/research-kingdom/references/profiles/world-economy-5.2.5.md)

| Agent | Focus |
|---|---|
| `research_question` | Question, core claim and significance |
| `research_originality` | Closest prior work and the contribution it leaves open |
| `research_methods` | Design, assumptions, derivations and alternative explanations |
| `research_evidence` | Sources, claim support, integrity gates and verification depth |
| `research_visuals` | Direct inspection of figures, tables and other displays |
| `research_language` | Sentence meaning, argument progression, claim–evidence links and the statement validity audit |
| `research_reader` | Independent comprehension test on the locked manuscript |
| `research_publication` | Verified publication stages, versions and duplicates |
| `research_discipline` | Official field scope, 0–5 anchors and external benchmark calibration |
| `research_writer` | Authorized narrative revisions from the audited claims and boundaries |
| `research_council` | Final manuscript review, research responsibilities, nominations and open seats |
| `research_taste_committee` | Final qualitative judgment of economics research and the case for stopping revision |

## Run the local audit

The Python helper calculates from evidence records you supply. Python 3.10+ is sufficient.

```sh
python skills/research-kingdom/scripts/audit.py review examples/rain-garden-review.json
python skills/research-kingdom/scripts/audit.py portfolio examples/rain-garden-portfolio.json
python skills/research-kingdom/scripts/audit.py language /path/to/language-review
```

For an L and Q review, copy the shared records to a private work folder, fill them for the exact manuscript version, then point `language` at that folder. [Review templates](skills/research-kingdom/assets/language-review) · [Rubric](skills/research-kingdom/references/rubric.md) · [Discipline profiles](skills/research-kingdom/references/discipline-profiles.md) · [Record format](skills/research-kingdom/references/records.md) · [Governance](skills/research-kingdom/references/governance.md)

## Bonfire BIU integration

Create a private kingdom from the terminal and open its personal page in Bonfirework.

```sh
python skills/research-kingdom/scripts/biu_quickstart.py "My Research Kingdom" --open
```

Add `--register` for a new BIU account or `--rubric path/to/rubric.json` for a custom assessment system. The broader API for teams and manuscript reviews remains a draft. [Quickstart and API contract](api/README.md)

## Author and research

**Peiyuan Cai** is the author and maintainer. His academic affiliation is the Department of Economic and Mathematical Modeling, Faculty of Economics, RUDN University. [Author on GitHub](https://github.com/CPYMSU) · [RUDN department information](https://eng.rudn.ru/science/conferences/international-competition-of-student-project-management-quotskyrocket-projectquot) · [RUDN affiliation in the journal record](https://1economic.ru/lib/127434)

His research goal is to build a **mathematical bridge from micro to macro**. He studies how firms' pricing, production, and trading decisions add up to changes in inflation, industrial output, and trade, and which mechanisms can be inferred from aggregate data.

- **Production and trade diversion.** A two-market model describes how an additional export order can be met by expanding output or redirecting existing sales, depending on supply conditions and other buyers' demand. [Market size and industrial significance](https://1economic.ru/lib/127433)
- **Shock size and duration.** A co-authored preprint uses event windows and a volatility model to distinguish the size of market shocks from how long they last. [Differentiated crisis transmission in sanctioned markets](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5943490)

For a workflow focused on economics papers and theses, see the [Economics Research Evaluation companion Skill](https://github.com/CPYMSU/econ-research-evaluation).

## Contribute

Use an issue or pull request to share a field-specific rubric, a correction to an evaluation rule, or a small worked example. Tell us what counts as evidence in your discipline and give a case where applying another field's assumptions would distort the assessment. Use synthetic, public, or explicitly licensed materials. [Contribution guide](CONTRIBUTING.md) · [MIT license](LICENSE)
