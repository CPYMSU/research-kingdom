# Bonfire BIU integration

## Terminal quickstart

Create your private Research Kingdom with Python 3.10 or later. The command prints a personal Bonfirework link. Add `--open` to open it in your browser.

```sh
python skills/research-kingdom/scripts/biu_quickstart.py "My Research Kingdom" --open
```

Use your BIU username and password at the terminal prompts. The password prompt hides input. To create a new BIU account in the same terminal flow, run the command with `--register`. You can include `--username my-name` to skip the username prompt. The first browser visit asks for normal BIU sign-in if the browser has no active BIU session.

Add `--rubric path/to/rubric.json` to provision a custom assessment system at creation. The sample rubric below uses the current JSON structure. For automation, set `BONFIRE_BIU_ACCESS_TOKEN` to an authorized BIU session access token in the process environment. The command keeps login credentials and tokens in memory and prints only the page link on success.

| Quickstart API | Purpose |
| --- | --- |
| `POST /api/auth/login` | Sign in with a BIU account and request the BIU tenant |
| `POST /api/biu/research/register` | Create a BIU research account when requested |
| `POST /api/biu/research/kingdoms` | Create one private kingdom with a name and optional description and rubric |
| `GET /api/biu/research/kingdoms` | Find your kingdom and its published link |
| `POST /api/biu/research/kingdoms/{id}/rubric-versions` | Publish a new rubric version for your kingdom |

Repeated creation with the same initial settings returns the existing page. If account creation succeeded before kingdom creation was interrupted, use the original username and password and rerun without `--register`.

To change the assessment system later, pass the identifier from your page's `kingdom` parameter and the updated rubric file. Bonfire creates a new rubric version for that kingdom.

```sh
python skills/research-kingdom/scripts/biu_quickstart.py --kingdom YOUR_KINGDOM_UUID --rubric path/to/rubric.json --open
```

## Draft full API

The OpenAPI file proposes a wider BIU service for individual and team workspaces, with separate version histories for their rubrics. It uses `https://api.example.invalid/v1` as a placeholder. [Draft OpenAPI contract](openapi.yaml)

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

### Local V2.7 capacity governance

CRS-V1.0 is implemented in the local Skill verifier, with six fixed weights and a separate AQS record. The draft remote BIU API and quickstart do not establish that the server implements the new source-seal, absence, abstention or eligibility rules. Use the local [capacity verifier](../skills/research-kingdom/references/comprehensive-research-score.md) as the current economics governance authority. Do not label server-provided legacy scores or ranks as formal CRS until a compatible backend and migration have been verified. Existing server data and credentials are unchanged.

## Workspace access

The draft contract uses short-lived BIU OAuth access tokens. BIU would support authorization code with PKCE and enforce the token’s issuer, audience, expiry, and scopes on every request. Each client receives a user-delegated access grant. The service resolves the active workspace from the token and checks membership and roles on every resource operation. Creating a kingdom assigns ownership to the authenticated researcher. A caller with access to the kingdom but insufficient scope or role receives `403`. A missing resource or one outside the caller’s workspace returns `404`.

Every create request carries an `Idempotency-Key`. A retry by the same authorized principal for the same request reuses the original result. The server rejects reuse of that key with a changed body in the same operation. Manuscript registration stores metadata only, and reports are private content within their kingdom. Portfolio counts group manuscripts and reviews under their work IDs.
