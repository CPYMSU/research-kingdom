# Rehearsing a reply

Use a rehearsal to discover what another reader can infer or locate. A simulated recommendation provides no probability of acceptance and no evidence of the journal's decision. A reviewer can accept a change while the numerical check remains open.

## Protect the inputs

Use only authorized readers and material. Keep private manuscripts, reports, replies and any outputs within the approved workspace. The optional `scripts/rehearse.py` invokes an external Claude service, transmitting the supplied documents. Run it only if that service, transmission of those documents and any costs are authorized. Otherwise use an authorized independent reader where available or report that no independent rehearsal occurred. A local review of the files can proceed.

For authorized external use with non-sensitive material, the command takes text or Markdown files.

```
python scripts/rehearse.py --report report.md --reply reply.md --manuscript paper.md --appendix appendix.md --out rehearsal/new
```

Use a fresh output directory. For a simulated editor use `--role editor` and supply the actual decision alongside the relevant reports. Label a missing decision and limit the exercise accordingly.

## Give a fair reading

Start a fresh session with only the relevant prior report or decision, reply, corresponding revision and necessary supporting material. Keep the intended answer, private planning and later judgments out of the first pass. State any limits on isolation. Ask each reader what the revised claim means, which comparison they found, which sentences state a doubt without explaining it, which of the authors' own sentences they could quote against the paper, what remains unanswered and which passage led them there. Keep each part of a compound objection separate.

When a matched earlier version is available, give a fresh reader the inputs that preceded the known decision. Compare the reading with the withheld report afterward. Did the reader find the same substantive issue or miss a specific objection? A matching overall recommendation can hide different reasons. A reader who has seen the answer can help diagnose the discrepancy but no longer supplies a blind assessment of it.

## Act on evidence

Check each concern against the source, including issues raised by only one reader. A simulated objection is an argument like any other. It changes a claim only when the evidence bears it out. Agreement among readers can reflect a shared misunderstanding. Verify the quoted passage, table location and method. Distinguish a confirmed defect from missing evidence or a stylistic preference. A request for data beyond the study may call for a reasoned response, a narrower claim or a separate research proposal.

After edits, recheck the affected claim, references, numerical comparisons and any new consequences. Stop when the material questions have been addressed or explicitly recorded as unresolved. Avoid tuning the paper to a simulated vote. Report to the author which inputs and readers were used, limits on independence, what was learned and what remains open. Keep the exercise out of letters and manuscripts.
