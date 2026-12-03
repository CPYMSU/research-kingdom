# Review findings and revision decisions

Use a standalone, versioned revision-opinions file before an authorized manuscript edit. The Chair prepares it after reviewing the material findings and before the writer or a delegated editor starts changing the draft. For a short edit, one well-specified entry can cover the requested scope. When the author asks for revision advice alone, deliver the file as the proposed revision plan.

## Prepare the file

Use the [revision-opinions template](../assets/evaluation/revision-opinions.md). Record the work ID, locked source version and digest, authorized scope and intended destination, and the applicable confirmed proposition and author brief. For several artifacts, identify each affected file and where the same claim appears. Link each opinion to its original review, author request, or a finding checked during preparation.

For every material opinion, give it a stable ID. Identify the location and the consequence for the argument, evidence, or reader. State the Chair's disposition and why. Adopt a supported request as given, adapt it to address the underlying issue, decline it with the reason, or defer it pending a named check or decision. For adopted or adapted items, specify the concrete change, the responsible editor, the intended scope, and how the finished draft will be checked. Routine edits within one assigned passage can share an item.

Use the confirmed author brief for requirements and the approved proposition for the research claim. The revision-opinions file records decisions about the work to do. Writing authorization comes from the author. Follow the existing author workflow for a change to the approved proposition, a material new author requirement, or a request beyond the authorized scope.

## Bind and execute the handoff

Save the file before editing as, for example, `REVISION_OPINIONS.v001.md`. Use a current committee record for a new revision. Bind the selected file and version to the locked source, then verify the writing handoff for the named new draft. Run these from the Skill directory or use the installed script's full path.

```sh
python scripts/committee_review.py record-revision-opinions committee.json --document REVISION_OPINIONS.v001.md --version v001 --out committee-for-write.json
python scripts/committee_review.py check committee-for-write.json --for-write draft-revised.docx
```

Give each editor the exact file version, assigned item IDs and source passages. Work on the adopted and adapted items within the authorized scope. If a consequential new issue changes an item, preserve the earlier file, record a revised decision in a new version, and bind it before editing the affected passage. Refer changes involving the approved proposition or scope through their existing approval records.

After drafting, match the new text to the item IDs. For each assigned item record its outcome, its location in the new draft, and the evidence or reading check performed. Explain any incomplete item or material departure. The Chair checks the joins and the completeness of the disposition record before delivering the new draft and the short revision report. Keep the pre-edit opinions as the record of the decisions used for that draft.
