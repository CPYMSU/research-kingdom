# Contributing to Research Kingdom

Researchers, students, librarians, and research software engineers are welcome. One realistic example can show where a rule works and where a discipline needs a different check.

## Propose a discipline profile

In an issue or pull request, describe the type of contribution and the evidence appropriate to it. Show which existing rubric dimension needs a field-specific interpretation. Include an example, an unresolved edge case, and how a reviewer could verify an improvement. Discuss weight changes separately so old and new scores can stay comparable within their rubric versions.

## Share a worked example

Label synthetic cases. For published work, link to a durable source and reuse text or figures only when permitted. Strip credentials, private paths, identifiers, unpublished reviewer correspondence, and restricted data. Include enough context for another reviewer to reproduce the claim and evidence judgement. If an example contains an intentional failure or an unknown item, make its testable behavior clear.

## Validate a change

Run the two example commands in the README after changing scoring or portfolio behavior. Test changes to thresholds, missing evidence, deduplication, or approval with a focused regression case. Describe what you checked in the pull request.

For V2.7 capacity or governance changes, also run `python -m unittest discover -s skills/research-kingdom/scripts -p test_research_capacity.py -v`. Keep the historical AQS and weighted-score replay behavior unchanged. Test fixed denominators, verified absence versus unknown, abstention and reassignments, exact source/seal matching, scientific holds, and stale governance eligibility. Do not equate synthetic tests with real scholarly reviews.

## Number a Research Kingdom release

The Research Kingdom Skill uses a single middle digit for feature releases. Advance from `2.8.0` to `2.9.0`, then to `3.0.0` and `3.1.0`. Apply the same rollover after each `x.9` feature line. Patch releases, academic rubrics and other Skills keep their own numbering.

Check the version in `skills/research-kingdom/SKILL.md` with `python -B skills/research-kingdom/scripts/test_release_version.py`. Use that version in the release title, tag and archive name. Verify that the published tag resolves to the tested commit.
