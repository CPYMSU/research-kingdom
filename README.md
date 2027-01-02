# Research Kingdom

**Three slots for a full review.** The [central dispatcher](skills/research-kingdom/references/orchestration.md) reserves native sessions within the live budget, resumes from a private checkpoint and audits each contribution. It uses the existing coordinator. The roster covers 47 current roles and one historical role. The research question determines which duties apply.

**Can successful price competition drive out the very rival that keeps prices low?** The [Institute for Economic Question Discovery](skills/research-kingdom/references/question-discovery.md) under Taste now generates economic questions through eight independent approaches before six blind tests. Every new review includes a separate report, even after rejection. The [teaching atlas](skills/research-kingdom/references/question-atlas.md) contains four two-layer standards and questions drawn from twenty works by economics laureates. The [new exercise](skills/research-kingdom/references/theory-frontier.md) gives readers an established result and asks for a new question. Run `python skills/research-kingdom/scripts/guide.py route discovery`.

**How does a paper speak the language of its field without sounding inflated?** A concept of the field belongs in a text when the text has earned it, and then it takes the place of a description. The [expression base](skills/research-kingdom/references/expression-base.md) gives for each concept its meaning, the condition that earns it, its nearest neighbour and a sentence of a published work that uses it. Writers choose the relation first and the word second. Reviewers find concepts that are described and never named, terms without their condition, and stories in place of analysis. After a revision `compare` lists crowded sentences, repeated phrases and lost numbers. [How a work begins](skills/research-kingdom/references/openings.md) shows how laureates open 69 dissertations, articles, books and lectures, and separates a dissertation from a book for the public. Economics is ready to use, and the same template builds a base for any other field. Run `python skills/research-kingdom/scripts/guide.py route expression`.

**Economic reasoning.** Use [ERES](skills/research-kingdom/references/economic-expression.md) to check how each finding changes the argument, diagnose removable prose and run [four blind tests](skills/research-kingdom/references/economic-blind-tests.md). For a new economics review start the desk with `--economics`. ELQA and the three institute scores retain their scales.

**What can several studies establish together?** [MK Research Synthesis](skills/mk-research-synthesis/SKILL.md) compares mechanisms, tests model compatibility and plans isolated readings plus a held-out prediction test. Install with `npx skills add CPYMSU/research-kingdom --skill mk-research-synthesis`. Run `python skills/research-kingdom/scripts/guide.py route synthesis` or use `$mk-research-synthesis`. See the [worked example](skills/mk-research-synthesis/references/replay.md).

**Why does each paragraph belong?** [Trace the argument](skills/research-kingdom/references/argument-review.md) across paragraphs and chapters. Reviewers separate author findings from their own ideas before scoring. Abstracts lead with scientific reasoning and qualitative meaning. Run `python skills/research-kingdom/scripts/guide.py route argument`.

**How do several studies become a thesis or a book?** Placed one after another they stay separate papers. The [long form](skills/research-kingdom/references/long-form.md) draws the whole system first and puts each study on the arrow that it carries. Every join is then derived. The earlier finding leaves two explanations open, the next study decides between them, and its answer changes how the earlier one is read. In the end the work has to prove something that nobody can learn from any of its studies alone. The record compares every quotation with its source, and the report says which missing step to close first. Keynes's *General Theory* shows how a book states its own joins. Run `python skills/research-kingdom/scripts/guide.py route thesis` or `route monograph`.

The [chapter atlas](skills/research-kingdom/references/narrative-atlas.md) separates 13 doctoral records by access and edition and maps 11 books. [Compare chapters](skills/research-kingdom/references/narrative-benchmarks.md) independently of the evidence graph. Check a defence claim or a change in reader judgment. [Joins in their authors' own words](skills/research-kingdom/references/author-joins.md) quotes how laureates and their students lead from one chapter to the next. In the dissertations of Koopmans and Mirrlees most of these steps are derived.

[Traditional Chinese](README.zh-Hant.md) · [Architecture](ARCHITECTURE.md) · [Try a case](#the-first-case) · [Install](#install-the-skill) · [Author and research](#author-and-research) · [Discussions](https://github.com/CPYMSU/research-kingdom/discussions)

**An open-source workflow for doctoral research, peer review and revision.**

A dissertation has to show how a claim follows from its evidence and what would change the conclusion. Research Kingdom brings that discipline to the way research teams work. Reviews are tied to exact manuscript versions. Each finding points to a passage, result or prior study and explains what the author can decide from it and which questions still need evidence.

The system applies separation of concerns to research. Specialist agents in Codex or Claude Code examine the evidence, the author controls the core proposition, and an independent Chair coordinates the argument and its revision. Assigned editors can work in parallel within shared terms and evidence limits. When a new draft arrives, the team can revisit an earlier judgment on its original record and see whether the revision resolved it.

**What does the study mean for the future and the world?** Every task begins with this question. The answer says what people believe or do today, who will judge or act differently, where else it holds and what can be asked from now on. It has to be false for another paper, so [five questions](skills/research-kingdom/references/future-and-world.md) keep it concrete. The system encourages works that open a field more than any others. Early econometrics is the example to follow. It turned theories that people could only argue about into questions that data can decide.

**Does the work prove a system?** A study may begin with something tiny, and its data and mathematics may stay narrow. It still has to discover the system behind the phenomenon, or prove that the phenomenon is the work of one. The [system standard](skills/research-kingdom/references/system-thinking.md) asks what the parts do to each other and to a larger whole such as a network, a market or a town, how far the load or the risk of this whole changes, and how the whole acts back on the parts. The model or the data have to show this, and the question, the main result, the explanation and the conclusion have to rest on it. Let the object stand alone. If the argument still stands, the work has explained one thing and its repair. Its Taste sum is then divided by two, it receives no formal grade, and the report opens with this finding. A result that touches a system on the way does not help, and neither does a wise last sentence. [Real papers](skills/research-kingdom/references/system-papers.md) show what the proof takes. One of them begins with power lines that fail and finds that the prevention of small blackouts can make large ones more frequent. The standard holds for choosing a topic, planning, writing, figures and revision as well.

**Before a manuscript passes internal review**, [all assigned reviewers must check six questions](skills/research-kingdom/references/readiness.md). A single necessary repair or a missing prerequisite blocks clearance. An incomplete check remains open. The decision is separate from academic scoring.

**What explains the finding?** [Trace the mechanism](skills/research-kingdom/references/mechanism.md) from the question through decisions, evidence and changed conclusions. Build an [offline mind map](skills/research-kingdom/references/mind-map.md) in [Mermaid](skills/research-kingdom/references/mermaid.md). Each node holds one term or one complete sentence. Open each question to follow the mechanism, its evidence and the conditions that change the answer. The optional local renderer produces linked HTML, PDF and individual SVGs. FreeMind export remains available. Try the [fictional orchard](skills/research-kingdom/assets/mind-map/orchard.json) where lower water use per hectare can make a larger area profitable to irrigate. From the repository root, run `python skills/research-kingdom/scripts/guide.py route mind-map`.

**How many steps support one claim?** [Trace the premises](skills/research-kingdom/references/claim-support.md) that must hold together and identify alternatives that could establish the same conclusion. A [fictional transit example](skills/research-kingdom/assets/evaluation/claim-support.json) separates recorded boardings from distinct riders. In a later revision, [check the decisions](skills/research-kingdom/references/revision-scope.md) across the manuscript, captions, supplement and replies. The [short entry point](skills/research-kingdom/SKILL.md#choose-the-mode) routes each task to its own guide.

The **Academic Writing Standards** teach 22 distinct academic functions, from the research aim and hypothesis to findings, novelty and the conclusion. **Research Identity Records** give each work versioned sources for these fields. A dissertation, its autoreferat and its presentation can draw on the same research decisions, with locators for each expression and an impact report when academic content changes. [Academic records workflow](skills/research-kingdom/references/academic-records.md)

The **V2.6 workflow** starts with scope and evidence, locks the relevant records, collects independent specialist interpretations and verifies their handoffs. It applies to economics, engineering, proof-based and interpretive work. The discipline determines what establishes a claim. Current overall scores come from the three institute leads after comparison with relevant primary research. [Order of work](skills/research-kingdom/SKILL.md#order-of-work) · [Discipline guidance](skills/research-kingdom/references/discipline-profiles.md)

**A report is an argument about your paper.** A language model tends to follow the text in front of it, and a critical report then turns it against its own author. The revision ends up doubting claims that the evidence still supports. [Argue the authors' case](skills/reviewer-acceptance/references/authors-case.md) starts from the paper's position, takes each comment apart and asks which sentence would be wrong if the comment were right. A claim changes for a verified fault or for evidence that contradicts it, and otherwise it stands. Counterevidence that bears on a claim stays visible. A result that came in only because the report set the topic appears in no document. The checks list claims that became weaker, replies that close on what the paper cannot do and any trace of a result that was meant to be left out.

**Reply to reviewers.** Open with a gracious acknowledgment and give each reviewer a direct answer, the verified change or reason, and a location they can check. You can revise [only the opening](skills/research-kingdom/references/reviewer-responses.md#open-with-thanks) while preserving the answers and receiving just the letters and formats you request. [Responding to editors and reviewers](skills/research-kingdom/references/reviewer-responses.md)

**Learn from public peer review.** Follow [eight open exchanges](skills/research-kingdom/references/public-peer-review.md) from a reviewer's question to the reply, subsequent decision where available and published paper. See what changed when a panel became a series of annual averages, a group comparison lacked a direct test or a correction missed related table entries. Use `python skills/research-kingdom/scripts/guide.py route public-reviews` to find the guide.

**When a reviewer returns to a point.** [Reviewer acceptance](skills/reviewer-acceptance/SKILL.md) separates the editor's requirement from suggested remedies and tracks each open question. Check the evidence behind the claim, [compare a reply to specific table cells](skills/reviewer-acceptance/references/claim-and-evidence.md#check-the-cited-cell) and decide what to stand by, show, explain, qualify, correct or decline. [Surgical revision](skills/surgical-revision/SKILL.md) applies authorized edits in Word.

**Is a surprising pattern real?** [Research exploration](skills/research-exploration/SKILL.md) searches data before the question is fixed. Each line of the search writes down a mechanism and a rule for giving it up, then computes, records every attempt and tries to explain its own findings away. Two scripts keep the record and look for common artefacts. The [fictional harbours](skills/research-exploration/references/worked-example.md) begin with four striking patterns and end with one.

**[Explore 25 economics figure cases](skills/mk-academic-figure/gallery/README.md)** across AER, QJE, Econometrica, JPE and ReStud. Each entry links to the source figure, reusable Python code, input data and rendered teaching preview.

**Can readers recover the finding?** Install [MK Academic Figure](skills/mk-academic-figure/SKILL.md) separately with `npx skills add CPYMSU/research-kingdom --skill mk-academic-figure`. Invoke `$mk-academic-figure` or use the `figures` route. Match MK Research Compute outputs, freeze the claim and compare two isolated readings. See the [replay guide](skills/mk-academic-figure/references/replay.md).

**Figures that carry the argument.** [Research figures](skills/research-figures/SKILL.md) plans the figures of a paper from its argument and draws them in one visual language at the size of the printed column. The numbers come from the analysis, and a mechanism appears as a move between two equilibria. The scripts stop when names collide, when the axes cut off data or when somebody typed a number by hand. They also put vector figures into a copy of the Word manuscript. The [gallery](skills/research-figures/assets/gallery.png) shows the nine figures of a fictional paper.

**Target-journal submission strategy (JOM-V1.0).** Name a journal and article type to obtain a dated journal profile, separate fit diagnosis, audience-oriented revision advice and fresh simulated editorial screening. JFS-V1.0 measures fit, not scientific rank or acceptance probability; author approvals and evidence remain binding. [Submission strategy](skills/research-kingdom/references/journal-submission-strategy.md)

**English language quality (ELQA-V1.0).** A07 combines an offline rule candidate scan with actual contextual language-model review. A deterministic Python calculator validates sentence coverage and confirmed error records, then computes grammar (35%), readability (30%), mechanics/style (20%) and vocabulary (15%) scores. Serious errors and meaning checks stay separate; the provisional internal target is 95, not a publisher-equivalent score. [English quality protocol](skills/research-kingdom/references/english-language-quality.md)

**V2.7 comprehensive economics capacity (CRS-V1.0).** Full economics assessments retain the three independent academic judgments and their AQS while reporting a separate fixed six-dimension capacity score: thought 20%, originality 20%, empirical results 20%, mathematical results 15%, real-world significance 15%, expression 10%. A verified absent empirical/model result scores zero; incomplete or abstained judgments withhold the total. The independent lead records and exact source are required for formal capacity ranking. [Capacity protocol](skills/research-kingdom/references/comprehensive-research-score.md)

**How a scholar reads the page.** Read page openings and paragraph leads together, then test that first impression against the full argument. A reader who sees a striking fact should be able to tell which decision or explanation turns on it. The [reading pass](skills/research-kingdom/references/reading-path.md) guides writing and review. The [delivery check](skills/research-kingdom/references/delivery-review.md) keeps missed functions and unresolved findings visible across drafts.

**Every sentence on the page has to work.** A text cut to its length limit often keeps every fact and loses its reader. [Plan the space](skills/research-kingdom/references/sentence-check.md) first, remove whole points and finish the sentences that stay. The [sentence check](skills/research-kingdom/scripts/sentence_check.py) lists unexplained codes, comparisons without a baseline and runs of clipped sentences, and shows what each edit dropped. A finding closes only when someone who did not edit the text confirms that the problem is gone.

**A doubt needs its explanation.** “The result should be interpreted with caution” gives readers the authors' worry and withholds its cause. [Replace the sentence with the analysis](skills/research-kingdom/references/paragraph-review.md#remove-defensive-prose) of what the result measures, what produces it, how large the difference is and what still holds. When two methods disagree, [test the explanation](skills/reviewer-acceptance/references/claim-and-evidence.md#explain-a-discrepancy) before writing it down. The sentence check and the reply check list common defensive phrases, each with the question it leaves open.

**Is it worth reading?** An editor asks this before any review. The [Taste desk](skills/research-kingdom/references/taste-desk.md) writes the idea without its names, follows it step by step and lays it beside [more than fifty core ideas](skills/research-kingdom/references/core-ideas.json) of economics and complex systems. A work receives a Taste score of 0 and no review when it only reports a phenomenon, when its steps do not fit, or when it explains how the parts behaved and never asks what the people behind them took to be true. Finding the seal that failed does not explain [the loss of the shuttle Challenger](skills/research-kingdom/references/system-thinking.md#every-link-joins-a-fact-and-a-judgment). A rejection takes two editors who read alone, and it has to quote the exact place where the argument stops.

The editor answers eight questions. [Phenomena and judgment](skills/research-kingdom/references/phenomena-and-judgment.md) shows how a study can answer them.

| | Question |
| --- | --- |
| 01 | Has the author found an objective phenomenon in the real world that is worth explaining? |
| 02 | Does the author trace the historical and actual causes that brought it about? |
| 03 | Does the author identify the people or bodies whose decisions shape the system? |
| 04 | Does the author study what they knew, what they had experienced and what they could not see at the time? |
| 05 | Does the author explain why they judged and chose as they did? |
| 06 | Does the author prove how these choices together change the objective system? |
| 07 | Does the author study how the outcome acts back on later judgments? |
| 08 | Do real data and experience support this mechanism, and does it reveal a rule of general meaning? |

**No reviewer may answer for the author.** What the author did not study earns nothing, even when every reviewer can easily imagine it.

**Five questions to read with.**

1. **Why is the world as it is today?**
2. **How else could the world have been?**
3. **Who, with what understanding and under what constraints, led the world to today, and through which choices?**
4. **At which moment were the other possibilities destroyed, and did the people of the time know that they were destroying them?**
5. **Which futures, still unnoticed, are we destroying today through choices that seem sensible?**

> We study the history that happened in order to understand why the histories that did not happen lost their chance, and to recognise the future that can still be changed today.

**How far does a work go, and why does it stop there?** The editor finds out which of [twelve levels](skills/research-kingdom/references/research-levels.md) a work contains, whether each grows out of the one before, where the chain ends and for which reason. Then the editor decides. A work that ends before anybody judges or chooses goes no further.

| | Level | Its question |
| --- | --- | --- |
| **I** | Observation | What happened? |
| **II** | Regularity | Which phenomena follow a common rule? |
| **III** | Cause | What brought these phenomena about? |
| **IV** | Mechanism | Through which process did the cause lead to the result? |
| **V** | Understanding and judgment | How did people understand the world as it was then? |
| **VI** | Choice and constraint | Why did they choose as they did, with what they knew and under the conditions of the time? |
| **VII** | Interaction | How did the choices of different people change, offset and amplify each other? |
| **VIII** | Emerging order | Why did countless individuals together create a result that none of them had designed? |
| **IX** | Balance of forces | Which forces kept the existing order, and why had the change not come before? |
| **X** | Critical change | Which growing push or which fading resistance made the system change direction at this moment? |
| **XI** | Irreversibility | When did the system lose the ability to return, and when did people notice? |
| **XII** | The making and the loss of possibilities | Why did history realise this possibility in the end, while others that had really existed disappeared step by step? |

**What remains when the cases are forgotten?** A good work in economics lets its readers forget which cases it used and still remember how it taught them to understand the world. The editor therefore covers all places, firms, years and figures and [reads what is left](skills/research-kingdom/references/taste-desk.md#the-seven-audits). When this is nothing, or only what everybody knew before, two editors can reject the work with 0, and the author builds the argument again. This holds for a short paper and for a book. Six further audits ask what each case is there for, how choices make the whole and the whole changes the choices, and whether openings and endings alone tell the theory. `python skills/research-kingdom/scripts/read_theory.py cover paper.docx --standing` shows a text without its cases (add `--hide NAME` for a name that keeps standing, and for every name in a Chinese text), and [The theory leads, the example serves](skills/research-kingdom/references/theory-leads.md) shows how to write it.

**Is a thesis or a book one work?** The editor then also [checks every chapter and every join](skills/research-kingdom/references/taste-desk.md#a-thesis-or-a-book). Does the text derive the next chapter from what the last one left undecided, or does it only announce it? And what does the whole prove that no chapter proves alone? If there is nothing, the work is a collection. Two editors can reject it, while each paper in it may still stand by itself.

**Every reading ends in a [complete report](skills/research-kingdom/references/taste-desk.md#every-reading-ends-in-a-complete-report),** whether the work goes on or is rejected. It says what stands, where the thinking stopped, which question comes next, what would answer it, and what the author would learn if the explanation turned out to be wrong.

**Every reader gives an [opinion and advice of its own](skills/research-kingdom/references/independent-opinions.md).** Each editor and each of the three institutes writes them before seeing the others, names the passage, and says what to change and how to tell that it has been done.

[System dynamics](skills/research-kingdom/references/system-dynamics.md) shows how to find the force that moves a system, the force that holds it and the point of no return. These pages are a standard of taste and a way of writing. Their terms stay out of the paper.

**When did people lose their choice, and when did they notice?** The easy choices go first, while the figures still look good. A study dates [both moments](skills/research-kingdom/references/system-dynamics.md#the-choices-that-disappear) and explains the distance between them. Evidence may also overturn the point of no return. To show [which force protects a system that always returns](skills/research-kingdom/references/system-dynamics.md#when-the-system-always-returns) can be just as deep a discovery.

**Where does a score come from?** Each institute answers one question of its own and decides [twenty statements about the work](skills/research-kingdom/references/institute-scores.md) with yes or no. A yes needs a quoted passage. What nearly every text can show earns 2 points, and what few works achieve earns 8, so a score can lie anywhere from 0 to 100. Earlier versions used one table of general quality for all three institutes. A careful but ordinary paper could receive 80 points, and a failed check did not lower the number. Good work elsewhere can no longer balance an error in the central result. The upper end is set by [works that changed what people know or do](skills/research-kingdom/references/ruler.md), from Snow's two water companies to Akerlof's used cars.

**Who sets the bar where no preset exists?** Agents do, and they set it extremely high before anybody scores. Two researchers search alone for the greatest works of the field and for the proof that its strictest people demand. Every source is opened, and a third researcher tries to bring each entry down. The result is a [benchmark](skills/research-kingdom/references/benchmark.md) that is locked into the plan. Benchmarks for [economics](skills/research-kingdom/references/benchmarks/economics.json) and for [structures and infrastructure networks](skills/research-kingdom/references/benchmarks/structures-networks.json) come with the Skill. Without a finished benchmark every score stays provisional.

**How far will a work travel?** Beside its score, each institute estimates how many of 100 comparable works this one will have left behind after ten years. Scientific Assessment counts the later works that rest on it, Scholarly Taste the people who think differently because of it, and Research Advancement the people who use it. The three places stay side by side and never change a score. We compared them with what became of articles from 2015. [Expected influence](skills/research-kingdom/references/expected-influence.md)

**Do different AIs reach the same result?** Two readers decide the same statements alone, and a different model is best as the second reader. A [guide](skills/research-kingdom/references/statement-guide.md) settles the doubtful cases, and a program lists the answers that differ. In our last tests two Claude models gave the same answer to 94 percent of the statements on taste and to 92 percent of the others. Their scores lay six to eight points apart on average, and out of nineteen works they filtered out the same seven. An AI from another maker has not been tested yet.

## Start a study before drafting

While the question is still open, start with [Research Exploration](skills/research-exploration/SKILL.md). It returns a ranked short list and the test that each candidate still has to pass.

Use [Research Protocol](skills/research-protocol/SKILL.md) for a new project or a replication. Choose the [general plan](skills/research-protocol/plans/general.md) or the [logic-map pilot](skills/research-protocol/plans/logic-map.md). Keep data and results in a private workspace. The first deliverable is an evidence report.

```sh
npx skills add CPYMSU/research-kingdom --skill research-exploration --agent codex
npx skills add CPYMSU/research-kingdom --skill research-protocol --agent codex
```

Install Research Kingdom as described below for academic records and manuscript handoff.

## Three institutes, one locked manuscript

```mermaid
flowchart TB
    Author["Author<br/>Research direction, core proposition, writing authorization"]
    Author --> Scope["Shared manuscript and research records"]
    Scope --> Science["Scientific Assessment<br/>Prof. Dr. Edmund Lu<br/>Assessment specialists"]
    Scope --> Taste["Economic Thought and Scholarly Taste<br/>Prof. Dr. Alexander Gu<br/>Seven experts and author liaison"]
    Scope --> Output["Research Advancement<br/>Prof. Dr. Benjamin Meng<br/>Five output specialists"]
```

The **Institute of Scientific Assessment** asks how sure a careful reader can be that the central claim is true. The **Institute of Economic Thought & Scholarly Taste** asks whether an informed reader understands better how the world runs, and whether the author brought that about. Its economists examine how people form expectations, choose under constraints, and change one another's options. The **Institute of Research Advancement** asks what is known or possible now that was not before.

An assessment of a complete paper defaults to a **read-only Three-Institute Review**. The same locked manuscript can be reviewed while its standalone core proposition is still a candidate or absent. Each lead first reads independently, weighs the specialists' evidence and compares the work with relevant primary studies. The joint report preserves each lead's score and disagreements and displays their equal-weight mean when all three give supported numbers on the same scope. Execution, scientific status and any eligible grade appear separately. The names in the diagram identify fictional AI roles. Scores apply within a matched field, design and claim scope. You can request a separate scored review of a comparable paper. [Score comparability](skills/research-kingdom/references/score-comparability.md) [Agent organization and assignments](ARCHITECTURE.md#agent-organization) · [Three Institutes Charter](skills/research-kingdom/references/three-institutes.md)

## How the work fits together

```mermaid
flowchart LR
    A["Author decision and versioned research records"] --> B["Lock the manuscript, proposition and scope"]
    B --> C["Independent readings and evidence checks"]
    C --> D["Three institutes seal their judgments"]
    D --> E["Joint report retains disagreements"]
    E --> F{"Author authorizes a revision"}
    F -->|Yes| G["Chair records decisions and assigns blocks"]
    F -->|Review only| J["Deliver the report"]
    G --> H["Integrate and verify a separate new draft"]
    H -->|A subsequent review| B
```

The review binds all findings to the same draft. An author-authorized revision turns selected findings into work with named owners and verification checks. A subsequent review can tell whether the change resolved the original finding. The [architecture guide](ARCHITECTURE.md) explains each handoff, its authority, what can run in parallel, and when a result stays open.

Created and maintained by Peiyuan Cai. [Author and research](#author-and-research) · [Review and revision workflow](skills/research-kingdom/SKILL.md)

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
| Search data for a research topic | Tables, a description of their columns and what is already known | A ranked short list, a record of every attempt and the test each candidate still has to pass |
| Plan, draw or redo the figures of a paper | The argument, the numbers behind the figures and the width of the text column | Vector figures in one style, captions that open with the finding, and the sentences that now need a change |
| Peer-review a manuscript or assess thesis defense readiness | Draft with figures and tables, plus the abstract or slides when relevant | An independently reconstructed contribution, evidence locations, material weaknesses and readiness findings |
| Compare all three institutes' judgments | One locked draft and available evidence, with proposition status recorded | Three lead-owned scores and reports, the available equal-weight average, and material disagreements |
| Review academic language and statement validity | An exact manuscript version and its core proposition | Located issues and their concrete effects on the reader |
| Check the originality of a paper or compare draft revisions | The core claim and closest prior work, or two identified manuscript versions | A traceable comparison of prior results and new contributions, or a revision assessment on the same rubric |
| Write in the concepts of a field, or build its expression base | The draft, or the field with what it studies | A list of passages to read, a checked ledger with one verdict and a rewrite for each, and a comparison of the old and new version |
| Build a benchmark for a field that has none | The field, what it studies and the kind of work, without the title or the findings | The greatest works of the field, its strictest demands on proof and its typical traps, each with a source and the strongest objection |
| Calibrate a discipline-specific rubric | Discipline, jurisdiction, degree level and research type | Source-backed 0–5 anchors, external calibration and a proposal for council review and owner approval |
| Audit submissions and publication stages | Work IDs with versioned submission and publication records | Counts of unique works, verified stages and outstanding confirmations |

[Skill instructions](skills/research-kingdom/SKILL.md) · [Runnable example with expected findings](examples/README.md) · [Codex subagents](.codex/agents) · [Claude Code agents](.claude/agents)

## Install the skill

In Claude Code one line installs all six Skills and 48 roles including twenty non-voting discovery specialists.

```text
/plugin install research-kingdom --marketplace CPYMSU/research-kingdom
```

In Codex and other hosts install each Skill by its name.

```sh
npx skills add CPYMSU/research-kingdom --skill research-kingdom --agent codex
```

The companion Skills are installed in the same way, for example with `--skill research-figures`. With GitHub CLI you can also install Research Kingdom using `gh skill install CPYMSU/research-kingdom research-kingdom --agent codex`.

### Try it in Claude Code

Start a new session, open the cloned repository and use the prompt below without the dollar sign. The roles start as separate agents that see neither your notes nor the conversation. A complete assessment needs at least six of them, and the Skill tells you the number first. [Roles in Claude Code](skills/research-kingdom/references/claude-code.md) shows each step.

### Try it in Codex

The installed Skill includes the specialist instructions. Ask it to evaluate a manuscript, thesis, passage, or portfolio. It assigns relevant Agents and preserves their independent findings. A scored full review uses the three institute leads and their sealed reports. [Review profiles and records](skills/research-kingdom/references/agent-reviews.md)

```sh
git clone https://github.com/CPYMSU/research-kingdom.git
cd research-kingdom
npx skills add . --skill research-kingdom --agent codex
```

Start a new Codex session and try the bundled example with this prompt.

> Use $research-kingdom to review examples/rain-garden-study.md. Ask the originality and evidence Agents to explain what the closest research established and what the results table adds. Give me their interpretations with source locations and unresolved checks.

In an existing workspace, named roles can be registered in `.codex/agents/` or written into `~/.claude/agents/` with `claude_agents.py`. A Skill-only installation can supply the bundled definitions to separately launched general-purpose Agents. Keep private manuscripts and records in a private workspace. Agent delegation uses the host's existing tools and permissions. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

## What it reviews

- **Manuscripts, theses and research syntheses.** Develop the core proposition in seven ordered steps, from the economic idea and observed contrast to a finding, its mechanism, a deeper inference and the judgment it changes. A sentence-level review follows the reasoning and locates the supporting evidence. [Seven-sentence core proposition](skills/research-kingdom/references/core-proposition-record.md#seven-sentence-core-proposition)
- **Academic language and argumentation.** Assess how an argument unit advances the confirmed proposition. Record located L02–L06 findings, contextual Q observations and W observations on claim preservation. Describe style effects on the reader. Pinned replays use their recorded diagnostic scores and worksheets. [Language diagnostics](skills/research-kingdom/references/language.md)
- **Independent paragraph comparison.** On a BonfireAi-enabled project, Codex or Claude Code records its own reading before seeing the BonfireAi proposal. It then decides whether to adopt, revise or preserve each paragraph with a reason tied to the source. The Chair can review consequential disagreements. [Paragraph comparison workflow](skills/research-kingdom/references/paragraph-comparison.md)
- **Read-only assessment.** Specialists work from particular results, comparisons and conditions toward an account of what the research contributes. Institute leads explain and score the whole judgment. CP, A, N, V, L, Q, W, T, G and R supply review questions and evidence. [Evaluation authority](AGENTS.md)
- **V2.6 Scholarly Taste Committee.** An independent Chair and seven specialists form their own readings before settling the paper's argument using the discipline's evidence and reasoning. The Author Requirements Liaison checks a versioned brief so the committee can address the author's binding requirements, preferences and context. The Chair integrates the work in an authorized revision. [Committee workflow](skills/research-kingdom/references/creative-committee.md) · [Author brief](skills/research-kingdom/references/author-brief.md) · [Economics writing library](skills/research-kingdom/references/core-proposition-library.md)
- **Review decisions before editing.** The Chair records the evidence behind the changes, the items to take forward, and how to check each change. Editors receive the versioned file and their assigned item IDs. The revision report links those IDs to the checked locations in the new draft. [Revision-opinions workflow](skills/research-kingdom/references/revision-opinions.md)
- **Check each highlight.** Would restoring the original introduce a data or statistical interpretation error, leave a reviewer’s comment unanswered, or overstate the evidence? Did the author or professor explicitly request this change? If all four answers are no, restore the original. [Four questions for each change](skills/research-kingdom/references/revision-opinions.md#check-each-highlight)
- **Research output quality review.** The author, Scholarly Taste Committee, or reviewing institution can ask a separate six-role team to check a finished proposition, chapter, paper or cross-study synthesis. The lead reads the output independently and delivers one qualitative, evidence-linked report on the findings used, concepts, reasoning, and the new judgment the work supports. [Output quality workflow](skills/research-kingdom/references/result-quality-review.md)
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
| `research_language` | Read-only ELQA English audit, language/argument diagnosis or assigned prose edits during an authorized revision |
| `research_reader` | Independent comprehension test on the locked manuscript |
| `research_publication` | Verified publication stages, versions and duplicates |
| `research_discipline` | Official field scope, 0–5 anchors and external benchmark calibration |
| `research_writer` | Revises assigned manuscript blocks and integrates the committee's work into a separately authorized new version |
| `research_journal_strategy` | Target-journal profile, fit diagnosis, targeted revision advice and fresh simulated editorial screening |
| `research_council` | Final manuscript review, research responsibilities, nominations and open seats |
| `research_creative_*` | Seven research interpretation and writing roles activated by an explicit committee request |
| `research_creative_chair` | Separate Chair with final academic authority over interpretation and expression |
| `research_taste_committee` | Historical V1.1 qualitative protocol |

## Run the local audit

The Python helper calculates from evidence records you supply. Python 3.10+ is sufficient.

```sh
python skills/research-kingdom/scripts/audit.py review examples/rain-garden-review.json
python skills/research-kingdom/scripts/audit.py portfolio examples/rain-garden-portfolio.json
python skills/research-kingdom/scripts/audit.py language /path/to/language-review
```

For current language diagnosis use the qualitative evidence template. The numerical examples replay their own historical records. [Assessment report](skills/research-kingdom/assets/evaluation/report.md) · [Historical worksheets](skills/research-kingdom/assets/language-review) · [Record format](skills/research-kingdom/references/records.md)

### Current economics capacity and governance

Use the six-row [capacity review](skills/research-kingdom/assets/evaluation/capacity-review.json) and [portfolio template](skills/research-kingdom/assets/evaluation/capacity-portfolio.json). The responsible institute leads add their exact two capacity rows to each independent /4 lead judgment before sealing. The local verifier recomputes the exact fixed-weight scores and accepts no missing-weight redistribution. For the new portfolio use:

```sh
python skills/research-kingdom/scripts/research_capacity.py portfolio /private/current-portfolio.json
python -m unittest discover -s skills/research-kingdom/scripts -p test_research_capacity.py -v
```

The rain-garden portfolio above is a historical example, not a current economics-capacity ledger. AQS and historical grades remain on their original terms. No new formal appointment is created without explicit owner approval.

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

## World Economy mock defence

[MK Dissertation Council](skills/mk-dissertation-council/README.md) runs independently or through the thesis route. It keeps evidence, objections and minority views separate from the three institute scores.
