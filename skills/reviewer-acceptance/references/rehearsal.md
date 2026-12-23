# Rehearsal

A rehearsal shows what a careful stranger still objects to. It does not predict the decision. The real reviewer has moods, a field, a history with the paper and things they did not write down.

## Why the readers must be strangers

A reader who knows the plan, the author or the project files reads the reply the way its authors do. `scripts/rehearse.py` starts each reader as a separate session without tools, project files, memory or this conversation. If you use another way to get readers, give them only the four documents and check that they cannot see anything else. In Claude Code, ordinary subagents see the user's memory index and project instructions, so they do not qualify.

## Calibrate first

Simulated reviewers tend to be kinder than real ones. Before judging the new version, run the same command on the last version that the real reviewer judged, with the report from that round, and compare.

| Compare | Good sign | If not |
|---|---|---|
| The overall recommendation | Same or stricter than the real one | Treat every "resolved" as unproven |
| The comments the reviewer repeated | Readers also call them unresolved or partly resolved | The readers miss what this reviewer sees. Give them the reports of both rounds |
| Form ratings | Close to the real ones | Note the gap, for example one step too kind, and read the new ratings with it |

If only one round exists, there is nothing to calibrate on. Say so.

## Read the result

- **Look at what all readers say.** An objection from every reader is real. One from a single reader may be noise, but check it against the paper, because a real reviewer is also a single reader.
- **Read the deciding sentences.** They show which words carry the judgement. If a reader calls a comment unresolved because of a sentence in the abstract, change that sentence.
- **Compare "claim as read" with the claim you meant.** If they differ, the abstract or the conclusion is unclear.
- **Check new concerns for facts.** Readers make mistakes. Look up a claimed classification change or a claimed error before acting on it, and keep the answer ready if it is wrong.
- **Compare versions with the same command**, the same number of readers and the same report. One reader more or less resolved is within noise.

Use `--role editor` for the person who decides. An editor asks a further question: is there enough here to publish?

## Stop

A rehearsal after a change often finds errors that the change itself brought in: a bound that one table contradicts, a table note that no longer fits the new rows, a condition lost in shorter wording. So run the readers once more on the final text, and act only on errors of fact and on comments that went back to unresolved.

Two rounds of changes are enough. Fix what all readers raise, then stop, even if some still ask for more. Chasing the last objection produces a paper written for the simulation: longer, more defensive, with new places to attack. If the readers still want something the data cannot give, the claim is too strong. Go back to the claim, not to the wording.

## Report it honestly

Tell the author how many readers there were, how they did in calibration, what changed between versions and what they still object to. Do not turn this into a probability of acceptance. Nothing about the rehearsal goes into the paper or the letters.
