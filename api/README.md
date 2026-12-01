# Bonfire BIU API proposal

Bonfire BIU could host a private research workspace for each researcher or team. Each workspace could contain several kingdoms, with a separate version history for each kingdom’s rubric. The OpenAPI file is a draft contract for that service. `https://api.example.invalid/v1` is a placeholder. [OpenAPI contract](openapi.yaml)

## A researcher's workflow

| Step | API call | What it records |
| --- | --- | --- |
| Create or find a kingdom | `POST /kingdoms`, `GET /kingdoms` | A private kingdom in the caller's workspace |
| Publish a rubric | `POST /kingdoms/{kingdomId}/rubric-versions` | An immutable version with the chosen dimensions, weights, scales, and gates |
| Register a work and its manuscript | `POST /kingdoms/{kingdomId}/works`, then `POST /kingdoms/{kingdomId}/works/{workId}/manuscripts` | One stable work ID and a distinct ID for the manuscript version |
| Save a review | `POST /kingdoms/{kingdomId}/reviews` | Assessments for the exact work, manuscript, and rubric version, with optional private Markdown |
| Read a review or count works | `GET /kingdoms/{kingdomId}/reviews/{reviewId}`, `GET /kingdoms/{kingdomId}/portfolio` | The saved review or counts of registered and reviewed works |

## Rubric versions

Weights use basis points. The criteria in each section must total 10,000, equivalent to 100%. Each criterion defines either a bounded numeric scale or a derivation from another section. Publish a new version to change the rubric. Earlier reviews retain their rubric version, and revisions to a manuscript get a new manuscript ID. A missing score stays unassessed, and a gate records its own `pass`, `fail`, or `hold` finding. Section scores and gate outcomes remain independent.

This request body defines a 70/30 rubric and a separate calibration gate for the synthetic rain garden study. [Worked study](../examples/rain-garden-study.md)

```json
{
  "name": "Bench study review",
  "sections": [{
    "id": "study",
    "label": "Study quality",
    "criteria": [
      {"id": "evidence", "label": "Evidence", "weightBps": 7000, "scale": {"min": 0, "max": 100, "step": 1}},
      {"id": "methods", "label": "Methods", "weightBps": 3000, "scale": {"min": 0, "max": 5, "step": 1}}
    ]
  }],
  "gates": [{"id": "calibration", "check": "Trace the flowmeter readings to calibration records."}]
}
```

## Workspace access

This proposal uses short-lived BIU OAuth access tokens. BIU would support authorization code with PKCE and enforce the token’s issuer, audience, expiry, and scopes on every request. Each client receives its own user-delegated access grant. The service resolves the active workspace from the token and checks membership and roles on every resource operation. Creating a kingdom assigns ownership to the authenticated researcher. A caller with access to the kingdom but insufficient scope or role receives `403`. A missing resource or one outside the caller’s workspace returns `404`.

Every create request carries an `Idempotency-Key`. A retry by the same authorized principal for the same request reuses the original result. The server rejects reuse of that key with a changed body in the same operation. Manuscript registration stores metadata only, and reports are private content within their kingdom. Portfolio counts group manuscripts and reviews under their work IDs.
