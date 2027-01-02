# Four independent diagnostics · ERES/1

[Research opportunity report](question-discovery.md) · The four expression tests remain independent. After the review, route proposed research questions to their own six tests.

Use the [expression standard](economic-expression.md) after the manuscript-only reads. The coordinator stores everything privately, freezes the text and answer key before dispatch, and sends one packet to each fresh reader. Hide identity, scores, examiner preferences, order cues, citations that give away the case, version names and prior feedback. Keep economic constraints and necessary measurements. Check for latent identifiers manually. A reader who recognizes the work, saw the key or participated in editing is ineligible. Use separate runs, preferably more than one model. Do not present simulated reactions as independent.

| Packet | Coordinator prepares | Reader returns | Adjudicator checks |
| --- | --- | --- | --- |
| case | Mask names, places, dates and case-specific numbers. Preserve ratios or inequalities essential to the claim. | Rule, mechanism, boundary, inferred premises | Can the explanation survive removal of the case without the reader inventing a premise? |
| order | Three or more paragraphs without numbering or join cues. Precommit necessary dependencies and allowed alternatives. | Label order and reason for each essential dependency | A valid alternate order passes. A guess at the exact order with no reason fails. Record the first unsupported join. |
| compression | A separate editor cuts a passage. Preserve the discarded spans in the key. Randomize A/B. | Which facts, mechanisms, qualifications or decisions differ, if any | If a cut loses nothing, flag dilution in the original. If it loses an indispensable premise, keep it. Judge density of the original, not speed. |
| transfer | A novel case and a competing explanation. Lock the discriminating prediction and boundary. Withhold the paper until the initial reply is retained. | Before and after judgments, confidence, reason, rival and reversal condition | Require correct transfer to the new constraints. Agreement with the original answer can pass with better reasoning. No observed change is separate from failure. |

## Private records

For English review use REVIEW/source.txt. Other reviews may use a frozen text copy and retain its digest with the review. In the following synthetic example replace each location and key with the actual reference and scoring criteria. Set masked to true only after a human or coordinator review.

```json
{
  "case":{"masked":true,"location":"§1","text":"A seller needs sufficient buyers to cover a restart cost. Buyers switch permanently.","key":"A shrinking base can block re-entry. Check renewals."},
  "order":{"masked":true,"location":"§2","blocks":["Purchases recovered.","The same volume can hide a larger leading share.","That difference matters when spare supply is proportional to sales."],"key":"Volume before allocation before capacity. Allow the first two to swap with justification."},
  "compression":{"masked":true,"location":"§3","original":"In the model orders recover, provided capacity remains available.","short":"Orders recover.","key":"Model scope and capacity condition lost."},
  "transfer":{"masked":true,"location":"§4","text":"A print shop leaves. Schools sign annual contracts elsewhere. When could it return?","lesson":"Buyers locked in until renewal cannot immediately fund a restart.","key":"Compare available demand at renewal with fixed costs. Contrast a permanent cost increase."}
}
```

```sh
python scripts/economic_blind.py prepare REVIEW/source.txt SPEC.json REVIEW/blind
python scripts/economic_blind.py reveal REVIEW/blind
```

Run reveal only after saving the transfer reader's initial reply as before.json with id, reader, run and answer. Give that same reader after.json and no key. For each test save NAME.reply.json in REVIEW/blind with packet id, reader, run, answer, receipt (host record reference), independent=true, withheld=true, recognized=false. Transfer must echo the commitment from after.json. Keep the original host evidence. The checker verifies the local packet and response bindings. It cannot prove who saw a document, authenticate a host or grade an economic explanation.

In eres.json set each blind item to status NOT_RUN, INELIGIBLE (give reason), PASS, MIXED or FAIL. For an executed eligible test give reader, run, reason and these nonempty text fields in the adjudication record

- case — rule, boundary
- order — sequence, dependencies
- compression — deleted, lost
- transfer — before, after, rival

Retain the packet manifest and original responses. No adjustment to scores follows automatically. Report all four statuses, relevant passages and disagreements separately. A missing reader leaves that test NOT_RUN. A failed forecast about the economics is distinct from a poor explanation. Repeat affected tests on a new version with new readers.
