# 中央智能調度中心 · Central Agent Dispatcher

**先確定哪些工作不可少，再看同時能做幾件。** 主控負責調度，不另佔一個子代理名額。四個總名額包含主控時，可用三個工作名額。第一個名額保留給當前學院的院長，另兩個讓專家接續工作。第二輪必須回到同一個院長會話。沒有空位時，已封存的工作等候交接。重啟後用 `resume` 核對會話，最後用 `audit` 看每位代理提出了什麼、依據在哪裡、影響哪個判斷。

**Use this queue for all new multi-role work.** The coordinator owns the database and calls the host's native tools. The command line schedules and checks evidence. It has no credentials, cannot start model sessions by itself and does not turn a shared conversation into independent reviews. Keep the database, reports, transcripts and unredacted paths in a private local directory outside the checkout and outside all agent sandboxes. Use one coordinator and one ledger per review. Share a host budget across simultaneous reviews by accounting for other work. Only open trusted coordinator-created databases.

## Start or resume

From the installed Research Kingdom directory, set `CASE` to an existing private workspace. Use a new database only for a new assignment. Tell the user the applicable scope, the live budget and any barrier to independent review.

```sh
python scripts/dispatch.py roster
python scripts/dispatch.py init "$CASE/run.sqlite" --route full --source "$CASE/paper.md" --host codex --total-slots 4
python scripts/dispatch.py resume "$CASE/run.sqlite"
python scripts/dispatch.py claim "$CASE/run.sqlite" --available 3
```

| Host | Budget inputs | Execution |
| --- | --- | --- |
| Codex | Use the host-reported child limit or total including the coordinator. Optional `--codex-config PATH` reads only `agents.max_concurrent_threads_per_session` and `agents.max_threads` from a trusted effective TOML file with Python 3.11+. | Start a fresh non-inheriting session for each independent assignment. Keep the native run ID for a returning lead. Close finished workers using the host's supported action. |
| Claude Code | Use `--host claude-code`. The adapter reads the positive `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` setting when present. Supply the actual session budget if more restrictive. | Use [Agent and same-session follow-up](claude-code.md). Preserve the returned ID. Never send the whole queue to a worker. |
| Other hosts | Use `--host generic --slots N`. With no hint, probe one slot conservatively. Use `--slots 0` if delegation or isolation is unavailable. | Bind one actual isolated context to each independent ticket. Without isolation keep the work pending and label shared-context advice provisional. |

Host references · [Codex configuration](https://developers.openai.com/codex/config-reference/) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents). No universal host limit is assumed.

The smallest reported ceiling wins. `--slots` excludes the coordinator. `--total-slots` includes it. `--busy` subtracts only unrelated occupied child sessions. The dispatcher counts its own reservations, active workers and retained leads once, including a running continuation. `claim --available N` caps new occupancy at the free lanes observed right now. A continuation that already owns a lane may proceed. `--max N` limits reservations in this call. Read the returned `jobs` and launch only those jobs. Refill as soon as a worker finishes. No batch barrier applies to unrelated work.

On each claim the adapter rechecks the configured environment or config file. After an explicit host change, supply all applicable limits again with `capacity`. Shrinking the ceiling never kills existing work. A refused launch reduces the working limit with a five-second pause. Sustained successes restore one lane at a time up to the ceiling. Update `--available` on every claim when headroom is known. Never probe by launching fake workers.

```sh
python scripts/dispatch.py capacity "$CASE/run.sqlite" --host codex --total-slots 4 --busy 1
python scripts/dispatch.py claim "$CASE/run.sqlite" --available 1 --max 1
```

## The coordinator loop

1. Read `resume` before allocating work. Reconcile active attempts against native logs. Use `next` as a hint. An empty claim may mean a hold, a dependency, capacity pressure or a gate. Only `check` establishes coverage.
2. Reserve ready work with `claim`. The ticket is private. Give the worker only the assigned material. A `packet` goes alone to a fresh context. Never send the task list, sibling names, order, scores, answer keys, examples, or absolute working directory to a blind reader. Respect the research protocol's access and tool limits. For a returning lead, target exactly `resume_run`. On native acceptance record the returned run ID with `start`.
3. Save the exact unedited reply, instruction and host evidence before reuse or discussion. For ordinary work pass a native receipt to `submit`. Mark `--stopped` only after the host confirms that capacity is free. A first-turn lead stays reserved by default. For discovery and theory forms write the worker's exact fields into `reply_to` with the real run, isolation and session reference. Keep raw outputs and the native transcript separately. Only the coordinator touches the ledger.
4. Inspect the actual evidence. A separate verifier, normally the coordinator, enters a literal excerpt from the retained reply, a source or packet locator, the role's own finding and the decision it changes. A correct confirmation, dissent, justified decline or open finding can fulfill a duty. Preserve opposing judgments. Never award extra credit for repeated votes. Use `verify` only after review. Reject a missing, contaminated or unsupported return with `fail`.
5. Refill available lanes. When the stage is verified, `advance` applies the next barrier and records any newly required work. Do not run the discovery generation or collection commands a second time. Require `check`, the route's substantive validators and the original authority to deliver, edit or publish.

```sh
python scripts/dispatch.py start "$CASE/run.sqlite" "$TICKET" "$RUN_ID"
python scripts/dispatch.py submit "$CASE/run.sqlite" "$TICKET" "$REPLY" --receipt "$RECEIPT" --stopped
python scripts/dispatch.py verify "$CASE/run.sqlite" "$TICKET" --reviewer "$VERIFIER" \
  --excerpt "$EXACT_TEXT" --locator "$LOCATION" --finding "$CONTRIBUTION" \
  --effect "$DECISION_EFFECT" --disposition dissent
python scripts/dispatch.py advance "$CASE/run.sqlite"
python scripts/dispatch.py audit "$CASE/run.sqlite" > "$CASE/duty-audit.json"
python scripts/dispatch.py check "$CASE/run.sqlite"
```

For a `first` omit `--stopped`. For a `form` or `packet` omit `--receipt` and set `REPLY` to `reply_to`. Return an original UTF-8 text or JSON record. Receipt fields follow [the native review](three-institutes.md). Record `host`, `run_id`, `exposure` set to `WITHHELD` only when verified, timezone-aware `dispatched_at` and `returned_at`, `input_record` and `inputs`. Each file descriptor has `path` and `sha256`. Use `codex` or `claude-code` for the respective adapter. Place instructions in a separate retained file. The first turn or editor takes the manuscript alone. For a specialist the manuscript comes first. Use only authorized support. For a second reader give the manuscript and the permitted scoring material, with scoring instructions in the input record. The lead's second turn receives only its sealed handoff. A receipt records observations. The host must check their truth and enforce isolation.

## Full review order

| Stage | Required work | Transition |
| --- | --- | --- |
| DESK | T02 reads alone. Save the exact editor object as its reply. A proposed rejection schedules A02 alone, without the first verdict. | On a first REJECT call `advance` for the second editor. Assemble unchanged rows in order, run [Taste desk](taste-desk.md) check and `advance --record desk.json`. A valid rejection has its own scientific exit code. |
| Desk opportunity | Run the entire independent sequence below even for a rejection. | REJECT closes institute scoring. SEND unlocks PLAN. |
| PLAN | Lock the exact source, benchmark, scope, evidence and proposition status. Retain the actual SEND. | `advance --record joint.json` with a current [joint plan](three-institutes.md) built with `--desk`. |
| INSTITUTES | Academic, Taste and Advancement each have one initial reading, six, seven or five specialists respectively, one independent second reader, and one same-session continuation. | Seal each initial reading before handing over interpretations. Keep the second reader's answers separate and resolve differences at the passage. Use the original handoff, judgment, seal and `prepare-exchange` commands. `advance --record exchange.json` checks the three seals and reconciles sessions and replies. |
| Exchange opportunity | Fresh sessions for the new review. No carry-over from the desk or scoring. | Verify both independent reports and the duty audit. |

Put the database after the action in every command, e.g. `python scripts/dispatch.py advance "$CASE/run.sqlite" --record "$CASE/desk.json"`. At initialization add applicable optional specialists with repeated `--extra` flags for A08 comprehension, A09 publication, A10 discipline, or T09 author liaison. Involve the liaison for material author requirements. Build a missing benchmark and run any separately required diagnostic using its own protocol and queue before the affected decision. Separate work must pass its own check. Never mark a required task optional to save capacity.

**Three lanes.** Start a lead and two of its specialists. Refill the latter lanes as workers finish. Favor work that frees the lead, then resume the same session once eligible. Do not open another lead if that consumes the last lane needed for its readers. Independent work may overlap between institutes. Exchange waits for all seals. With one lane run independent readers in sequence under embargo, then start the lead on the source alone. Release earlier findings only after sealing that first turn. If capacity shrinks under a retained lead, park a resumable session or recover a genuinely lost lead as described below.

**Discovery for each judgment.** Q01 frames the observed anomaly. Eight different creators Q11–Q18 independently generate or decline. Q19 accounts for every approach. Each candidate creates nine separate sessions across six blind tests. Q02 appears twice in independent contexts. A new Q03 examines the results or challenges an empty screen. The coordinator uses `advance` between FRAME, IDEAS, SYNTHESIS, TESTS and CHALLENGE, even for zero tests. Follow the [permitted inputs and response forms](question-discovery.md). The original report stays sealed.

For the standard SEND path without extras the total is 50 assignments plus nine per candidate across the two reports. The three continuations reuse the first leads. For example, no candidate at desk and one after exchange produce **59 assignments**, regardless of worker count. For a valid rejection without candidates the total is **13**. These are task counts, independent of academic merit.

```sh
python scripts/dispatch.py check "$CASE/run.sqlite"
python scripts/opportunities.py deliver "$CASE/exchange.json" --also "$CASE/desk.json" \
  --source "$CASE/paper.md" --dispatch-db "$CASE/run.sqlite"
```

For a rejection supply only the desk record. Each new dispatched review must use `--dispatch-db` at delivery. It checks the exact set of covered reports. For several separate ledgers check each one, then use the native combined delivery check across all records to catch reuse. Old review artifacts remain readable.

## Recovery and audit

```sh
python scripts/dispatch.py resume "$CASE/run.sqlite" --timeout 1800
python scripts/dispatch.py throttle "$CASE/run.sqlite" "$TICKET" --stopped --reason "$LIMIT_EVENT"
python scripts/dispatch.py fail "$CASE/run.sqlite" "$TICKET" --stopped --reason "$HOST_EVIDENCE"
python scripts/dispatch.py park "$CASE/run.sqlite" academic.first --reason "$DETACH_RECEIPT"
python scripts/dispatch.py lost "$CASE/run.sqlite" academic.first --reason "$LOSS_RECEIPT"
python scripts/dispatch.py retry "$CASE/run.sqlite" "$BLOCKED_TASK" --reason "$REPAIR"
```

- These are alternatives. A timeout flags uncertainty. The reservation stays occupied until reconciled. If launch happened just before a crash, bind the existing ID to the original claimed ticket. If a run is still live, wait. If it finished, submit the saved response. Only confirmed refusal or closure permits reclaim. Use `throttle` for a rejected unstarted reservation and `fail` for a failed attempt. Never launch an old reservation twice.
- Use `park` only for a verified first reader whose session is resumable and consumes no active slot. A lost lead requires a fresh blind first turn and new handoff. An interrupted continuation with uncertain exposure invalidates its first reading on failure. Independently verified specialists remain on record. Never assign a different ID to the old first seal. Preserve old files and use new paths for each attempt. A rejected structured form is archived before its fixed path can be reused.
- After three failed attempts by default a task blocks. `retry` needs a recorded remedy. Missing work has no waiver. SQLite transactions serialize local writers. Restore the original private workspace after a machine failure. The database alone lacks the source and transcripts. Preserve paths, input bytes and release. On changed evidence or a damaged partial native seal restore a consistent backup or begin a fresh version. Do not edit sealed responses. Keep a separate copy of the audit and original digests in the host record.
- `audit` covers all 47 current local roles and H01 for pinned historical use. It records each task, dependency, actual run, reply digest, evidence, decision effect, disposition, failures and unassigned reasons. `adopt`, `confirm`, `dissent`, `decline` and `open` describe how a contribution was used. An open scientific issue remains open. A missing reply or a repeated duty note is ineligible. `check` returns 0 for covered execution, 1 for unfinished work and 2 for invalid evidence. An execution check grants no manuscript points.

## Other routes

| Route | Input and coverage |
| --- | --- |
| `opportunity` | `--source PAPER --record REVIEW` for an existing private opportunity request. Use the same five barriers once. |
| `scoped` | `--profile PROFILE` and optional `--readers N` use the current academic assignment roster. |
| `committee` | Source, Chair, seven specialists, author liaison and a separate liaison check after the Chair's proposed disposition. Keep [brief and approval requirements](creative-committee.md). |
| `quality` | Source, independent Advancement specialists and a returning lead. |
| `reverse` | `--source BANK --record FOLDER` after the reconstruction deck is prepared. Fresh Q19 readers see one anonymous setting each. A separate Q03 grades the sealed round. |
| `frontier` | `--source BANK --record FOLDER` after [theory preparation](theory-frontier.md). Each anonymous card uses a fresh reader. Q20 sees the grading packet only after the whole round is sealed. |
| `tasks` | `--source PRIMARY --record TASKS.json` for additional work. Supply ordered objects with unique `id`, a current local `role`, an assigned `brief` and a list `after` of prior IDs. Keep permissions separate. Never use this route to waive a standard review. |

For example, a journal comparison and subsequent fit check can use the following private task list.

```json
[
  {"id":"venues","role":"T11","brief":"Verify current journal scope and identify the closest published comparisons.","after":[]},
  {"id":"fit","role":"A09","brief":"Check the resulting shortlist against the manuscript and venue requirements.","after":["venues"]}
]
```

The four assignment-only queues (scoped, committee, quality and tasks) cover scheduling. Apply their original scientific and author checks separately. For each resulting review use its own `opportunity` round. An external committee or companion keeps its own roster and audit. Include its live workers in `--busy`. Never impersonate it with local staff or count its work without its own receipt.
