# The benchmark of a field

A score means something only beside the best that a field has done. The benchmark names these works and the proof that the strictest people of the field demand. It stands before anybody scores, and it is extremely high on purpose.

**A field without a benchmark gets one from agents first.** Never score such a work on a general impression, and never lower the bar because no preset exists. The generic review and the generic plan hold the same standard as the review of an economics paper.

## Find the benchmark

```sh
python scripts/benchmark.py list
python scripts/benchmark.py show economics
```

| Benchmark | Status | Use |
| --- | --- | --- |
| [General](benchmarks/general.json) | GENERAL | The [ruler](ruler.md) as a record. It serves every field as a second comparison. With this one alone every score stays provisional. |
| [Economics](benchmarks/economics.json) | READY | Economics, international trade, finance and economic policy |
| [Structures and infrastructure networks](benchmarks/structures-networks.json) | READY | Engineering of structures, power, water and transport networks |

A benchmark fits when `covers` names the field of the work. A neighbouring field does not fit. A hydrologist would not accept a bar that economists have set.

## Build one when none fits

1. **Write a neutral brief.** It names the field, what the field studies and the kind of work. It leaves out the title, the authors, the findings and any score that somebody hopes for.

   ```sh
   python scripts/benchmark.py brief --field "Lake ecology" --object "how lakes and their communities change" --kind "field study" --out WORK/benchmark
   ```

2. **Send two builders out alone.** `builder-1` works as [research_discipline](../agents/research_discipline.toml) and begins with the proof. `builder-2` works as [research_originality](../agents/research_originality.toml) and begins with beliefs that the field has given up. Each gets its own file in a fresh context with access to the sources, if possible on different AI models. Neither sees the other or the work under review.
3. **Put the two lists together.** Works that both builders found are the safest. Open every link yourself. Drop an entry whose story the source does not support.
4. **Let a challenger attack it.** This third agent took no part so far. It gets `challenger.md` and the joint list, and it tries to bring every entry down. Check each correction at its source before you accept it. Record the strongest objection as `attack` and what the sources say to it as `answer`. Remove what does not survive and note it under `left_out` with the reason. A work that comes in after this step goes to a new challenger first.
5. **Check it.** `python scripts/benchmark.py check FILE` names everything that is missing. Without a gap the status is READY.
6. **Lock it into the plan** with `institute_review.py plan --benchmark FILE`. The plan records its SHA-256, so nobody can change the bar after the first reading. The three leads receive it in their second handoff. Their first reading stays free of it.

Tell the user before you start how many agents this needs. If the user wants none, one session can take the three parts one after another. Such a benchmark names a single run, stays a DRAFT and carries provisional scores only.

## How high is high enough

**A work enters only when all three answers are a yes.**

- Did it change what the field knows or does, and does somebody other than its authors say so?
- Did it begin with a particular case and show how the [system](system-thinking.md) behind it runs? The builder opens the work, or a source that quotes it, and notes the step that shows this.
- Did it survive the challenger?

Further rules keep the bar where it belongs.

- **There is no quota.** Six works are the least. If a narrow field has fewer of this rank, take the wider field and say so in `covers`. An empty place is better than a good work in a great one.
- **Several forms.** A field that knows only one kind of great work judges every other kind unfairly.
- **The proof comes from the strictest people,** such as a standards body, a trial register, the referees of a proof or the engineers who investigate failures. Each demand names a case that went wrong without it.
- **One good, ordinary work** shows where most published work stands and what separates it from the great ones.
- **Traps** show what looks like a great work and lacks the decisive thing.
- **A bar can rise and never sinks for a work.** Add works and demands in a new version with a new `id`. Remove an entry only when its story proves wrong. A pending review keeps the version that its plan has locked.

## What each institute takes from it

| Institute | Columns | Question |
| --- | --- | --- |
| Scientific Assessment | `settled` and `proof` | Which of these demands concern the central claim, and does the work meet them? They are the checks that a sceptic would ask for first. |
| Scholarly Taste | `saw`, `system` and `traps` | Does this work show its system as these works show theirs? Does it look like one of the traps? |
| Research Advancement | `before`, `followed` and `ordinary` | Which belief would the field have to give up now, and does the work go further than a good, ordinary one? |

Every lead puts at least one work of the field's own benchmark beside the work under review and names its `id`.

## Record

`benchmark.py brief` writes the empty record `benchmark.json`. Work names are free, everything else follows this form.

| Part | Content |
| --- | --- |
| `id`, `field`, `covers` | a short name with a version such as `lake-ecology-1`, the field, and the fields it fits |
| `system` | `parts`, `whole`, `return` and what is still `open` in this field |
| `works` | at least six with `id`, `work`, `form`, `link`, `before`, `saw`, `settled`, `followed`, `system`, `shown_by`, `attack` and `answer`. `shown_by` is the independent source for the influence. |
| `proof` | at least four with `demand`, `who`, `link` and `failed` |
| `ordinary`, `traps` | at least one with `work`, `link` and `missing`, at least two with `looks` and `lacks` |
| `left_out` | optional: famous or proposed works that are not on the list, each with `work` and `why`. The next version begins here. |
| `built` | `date`, the neutral `brief`, two `builders` and the `challenger`, each with its `run` and `model`, and `later_challengers` if works came in afterwards |

The program checks that nothing is missing. It cannot tell whether a work is great. That is the task of the builders, the challenger and whoever opens the sources.

A benchmark is not a [field profile](discipline-calibration.md). The profile holds the rules of an institution, such as a degree passport, and needs the approval of its owner. The benchmark holds works and proof from the published record. Show it to the author, who may name works to examine. A work enters by the same three questions, whoever proposes it.
