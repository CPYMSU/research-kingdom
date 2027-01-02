# MK Dissertation Council · 5.2.5

Independent practice for a World Economy defence. Unofficial and unaffiliated. Install by placing this whole directory in your agent host's skills directory. Python 3.10+ standard library. All records stay local. A host capable of isolated sessions supplies readers. The CLI never calls an AI provider or generates opinions.

> $mk-dissertation-council 請由 R01 主持，獨立審閱英文摘要第一段。先保留分歧，再討論哪一句推進了經濟學推理。僅評節選。

> $mk-dissertation-council Convene the full 5.2.5 panel for a mock defence. Ask one question at a time and retain minority opinions.

Run from this directory, substituting private paths. Use a new folder per run.

```sh
python3 -B -m unittest discover -s scripts
python3 scripts/council.py prepare /private/anonymous.txt /private/run1
python3 scripts/council.py read /private/run1 PLAN_RECEIPT
python3 scripts/council.py debate /private/run1 READ_RECEIPT
python3 scripts/council.py vote /private/run1 DEBATE_RECEIPT
```

Each command prints a receipt. Retain it separately. Between commands, have the host collect the following UTF-8 JSON objects. Use exact keys and nonempty string values. Preserve independent host session IDs and record paths. The host must verify their authenticity. Never give readers the session folder.

| File per seat | Fields in addition to id, session, record |
| --- | --- |
| R01.read.json | claim, line, quote, inference, keep, question, initial |
| R01.debate.json | peer, objection, evidence, test |
| R01.vote.json | decision, reason, response |

Replace R01 with the packet ID. X seats omit initial and submit no vote. Use a different session every turn. Read the numbered source line verbatim for quote matching. Keep decisions private until final tally. See [hearing](agents/hearing.md).

Default scope is extract (KEEP, REVISE, UNRESOLVED). For a whole thesis append `--scope full --panel all` to prepare. Use READY for defensible, MINOR for bounded corrections, MAJOR for new substantive work, REBUILD for a broken central argument and NOT_READY for indispensable missing work. Use `--panel R01,M01,I01,P01` for a smaller group. The sealed vote JSON contains the advisory tally. Preserve prior receipts and logs to detect edits. The program cannot establish truth, confidentiality, completeness of reading or institutional compliance.

[Public sources and limits](references/sources.md) · [Run instructions](SKILL.md)

Each enabled ID has a read-only TOML role under agents. Hosts may load the corresponding mk525 role for that ID or give its stage packet to a fresh generic reader. Enforce isolation through host permissions, since read-only access alone can still expose neighbouring files.
