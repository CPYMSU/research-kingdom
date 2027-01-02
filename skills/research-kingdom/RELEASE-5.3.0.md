# Research Kingdom 5.3.0 · 中央智能調度中心

**四個總名額包含主控時，還有三個工作名額。** 調度中心依實際名額和任務依賴分派工作。院長原會話保留到第二輪，專家完成後立即補位。重啟後先核對進度，每項工作都要留下原始回覆、證據位置和判斷的影響。初審退稿仍要交獨立研究機會報告。

[調度手冊與啟動指令](https://github.com/CPYMSU/research-kingdom/blob/v5.3.0/skills/research-kingdom/references/orchestration.md) · [繁體中文說明](https://github.com/CPYMSU/research-kingdom/blob/v5.3.0/README.zh-Hant.md)

## What changed

- The existing coordinator schedules 47 current local roles. One historical role remains reserved. Codex and Claude Code definitions match the bundled role contracts.
- The live budget combines reported limits, unrelated work, retained leads and host feedback. Free lanes refill without waiting for an entire batch. A refusal reduces pressure. A stale or lost session needs reconciliation before retry.
- The full route covers Taste admission, three independent institutes and separate research opportunity reports. Each surviving candidate receives nine independent assignments across six tests after eight creative methods. The two theory calibration routes retain separate keys and examiners.
- Private SQLite checkpoints retain reservations, runs, failed attempts and evidence. Verification requires a located excerpt and the effect of the role’s contribution. Delivery checks the exact review set against the ledger. No change to scoring, author authority or eligibility.

## Start

From the installed directory, substitute an existing private folder and the actual capacity.

```sh
python scripts/dispatch.py init /private/run.sqlite --source /private/paper.md --host codex --total-slots 4
python scripts/dispatch.py resume /private/run.sqlite
python scripts/dispatch.py claim /private/run.sqlite --available 3
```

Use `--host claude-code` for Claude Code or `--host generic --slots 3` for other hosts with three available child sessions. The coordinator must invoke native sessions and retain truthful receipts. Missing isolation keeps independent work pending.

## Verification and packages

The end-to-end regression uses synthetic native receipts, three lanes, an empty desk screen and one candidate after exchange. It checks 59 assignments, both reports, real protocol validators and restart behavior. This is a scheduling test. It makes no claim about live model quality or a universal host limit.

- `research-kingdom-v5.3.0.zip` contains the standalone Skill with scripts and bundled roles.
- `research-kingdom-plugin-v5.3.0.zip` includes the plugin, companion Skills and host-specific roles.
- `orchestration.md` and `SHA256SUMS` provide the operating guide and checksums.

Keep ongoing reviews on their original version and private checkpoint. For a new review install matching role files, restart the host and begin with a fresh private workspace.
