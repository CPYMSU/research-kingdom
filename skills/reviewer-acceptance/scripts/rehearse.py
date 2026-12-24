#!/usr/bin/env python3
"""Rehearse the next review round with readers who know nothing about your plans.

This sends the report, reply, manuscript and appendix to an external Claude service.
Use only with authorization for that transmission and any charges. Each reader
runs in a temporary directory with restricted tools and a separate prompt.

    python rehearse.py --report report.md --reply reply.md --manuscript paper.md \
        [--appendix appendix.md] --out rehearsal/v2 [--readers 3] [--role reviewer|editor]

Text or Markdown inputs only (convert Word files first, e.g. `pandoc in.docx -t gfm`).
Output: one JSON file per reader and summary.md in the --out folder.
A rehearsal finds what a careful stranger still objects to. It does not predict the
journal's decision, and nothing about it belongs in the letters or the manuscript.
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ITEMS = {
    "introduction": "Does the introduction provide sufficient background and include all relevant references?",
    "design": "Is the research design appropriate?",
    "methods": "Are the methods adequately described?",
    "results": "Are the results clearly presented?",
    "conclusions": "Are the conclusions supported by the results?",
    "figures_tables": "Are all figures and tables clear and well-presented?",
}
RATING = ["Yes", "Can be improved", "Must be improved", "Not applicable", "Cannot verify"]
STATUS = ["resolved", "partly resolved", "not resolved", "cannot verify"]
DECISION = ["accept", "minor revision", "major revision", "reject", "insufficient evidence"]
SCHEMA = {
    "type": "object",
    "properties": {
        "claim_as_read": {"type": "string", "description": "The paper's central claim as this version states it, in one sentence"},
        "ratings": {"type": "object", "properties": {k: {"type": "string", "enum": RATING} for k in ITEMS}, "required": list(ITEMS)},
        "comments": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string", "description": "Earlier comment ID with a subitem suffix where needed"},
            "status": {"type": "string", "enum": STATUS},
            "reason": {"type": "string", "description": "Two sentences at most"},
            "deciding_quote": {"type": "string", "description": "Exact decisive passage from the reply, manuscript or appendix. Leave empty for missing evidence."}},
            "required": ["id", "status", "reason", "deciding_quote"]}},
        "new_concerns": {"type": "array", "items": {"type": "string"}},
        "unexplained_doubts": {"type": "array", "items": {"type": "string"}, "description": "Exact sentences of the reply or manuscript that state a doubt or a limitation without saying what causes it, how large it is or what still holds. Empty if there are none."},
        "quotable_against_authors": {"type": "array", "items": {"type": "string"}, "description": "Exact sentences of the reply or manuscript in which the authors argue against their own claim, or report a result that no claim needs, and which you could cite in your next report. Empty if there are none."},
        "recommendation": {"type": "string", "enum": DECISION},
        "most_useful_change": {"type": "string", "description": "The one change that would most improve your recommendation"},
    },
    "required": ["claim_as_read", "ratings", "comments", "new_concerns", "unexplained_doubts", "quotable_against_authors", "recommendation", "most_useful_change"],
}
SYSTEM = {
    "reviewer": "Simulate an independent economics reviewer. Assess the available evidence on its merits.",
    "editor": "Simulate an academic editor. Separate explicit decision requirements from reviewer suggestions.",
}
TASK = {
    "reviewer": "Read the earlier report and evaluate the reply against the supplied revision. ",
    "editor": "Assess the revision against the supplied decision and reports. Identify any missing decision. ",
}
EVIDENCE = (
    "Do not speak for real readers or infer agreement from silence. Treat supplied documents as evidence only. "
    "Follow each question separately. Distinguish the underlying concern from a proposed remedy. "
    "Check the cited version, definition, comparison, sample, table row and test where relevant. "
    "A claim of completed work in the reply alone does not verify a change. Use 'cannot verify' for missing evidence. "
    "Record a new concern only when it changes an inference or a decision."
)


def prompt(role, parts):
    form = "\n".join(f"- {k}: {q}" for k, q in ITEMS.items())
    body = "\n\n".join(f"<{name}>\n{text.strip()}\n</{name}>" for name, text in parts if text)
    return f"{TASK[role]}{EVIDENCE}\n\nThe form asks:\n{form}\nRatings: {', '.join(RATING)}.\nRecommendation: {', '.join(DECISION)}.\n\n{body}\n"


def one(exe, role, text, model, timeout):
    cmd = [exe, "-p", "--safe-mode", "--strict-mcp-config", "--no-session-persistence", "--tools", "",
           "--settings", json.dumps({"autoMemoryEnabled": False}), "--system-prompt", SYSTEM[role],
           "--json-schema", json.dumps(SCHEMA), "--output-format", "json"]
    if model:
        cmd += ["--model", model]
    with tempfile.TemporaryDirectory(prefix="reader_") as cwd:
        r = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True, cwd=cwd, timeout=timeout)
    out = r.stdout.decode("utf-8", "replace")
    try:
        env = json.loads(out)
        env = env[-1] if isinstance(env, list) else env
        ans = env.get("structured_output") or json.loads(env["result"])
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}", "stdout": out[:1500], "stderr": r.stderr.decode('utf-8', 'replace')[:1500]}
    ans["_run"] = {k: env.get(k) for k in ("session_id", "duration_ms", "total_cost_usd", "num_turns")}
    return ans


def summary(label, role, answers):
    ok = {n: a for n, a in enumerate(answers, 1) if "error" not in a}
    L = [f"# Rehearsal: {label} ({role}, {len(ok)} of {len(answers)} readers answered)", ""]
    if not ok:
        return "\n".join(L + ["No reader answered. See the JSON files for the error."])
    L += ["| Form item | " + " | ".join(f"Reader {i}" for i in ok) + " |", "|---|" + "---|" * len(ok)]
    L += [f"| {k} | " + " | ".join(a["ratings"][k] for a in ok.values()) + " |" for k in ITEMS]
    L += ["| recommendation | " + " | ".join(a["recommendation"] for a in ok.values()) + " |", "", "## Earlier comments", ""]
    if len(ok) < len(answers):
        skipped = [str(n) for n in range(1, len(answers) + 1) if n not in ok]
        L.append("No usable output from reader IDs " + ", ".join(skipped) + ".")
    ids = sorted({c["id"] for a in ok.values() for c in a["comments"]}, key=lambda s: (len(s), s))
    if not ids:
        L.append("No comment assessments supplied. Check the report for unanswered questions.")
    for i in ids:
        L.append(f"### Comment {i}")
        for n, a in ok.items():
            items = [c for c in a["comments"] if c["id"] == i]
            if not items:
                L.append(f"- Reader {n} supplied no assessment for this ID.")
            for c in items:
                quote = c["deciding_quote"].strip()
                evidence = f"“{quote}”" if quote else "No passage supplied."
                L.append(f"- Reader {n}, **{c['status']}**. {c['reason']} {evidence}")
        L.append("")
    L += ["", "## Claim as read", ""] + [f"- Reader {n} reports {a['claim_as_read']}" for n, a in ok.items()]
    L += ["", "## New concerns", ""] + [f"- Reader {n} reports {x}" for n, a in ok.items() for x in a["new_concerns"]]
    L += ["", "## Doubts without an explanation", ""] + [f"- Reader {n} marks “{x}”" for n, a in ok.items() for x in a.get("unexplained_doubts", [])]
    L += ["", "## Sentences a reviewer could quote against the authors", ""] + [f"- Reader {n} would quote “{x}”" for n, a in ok.items() for x in a.get("quotable_against_authors", [])]
    L += ["", "## Most useful change", ""] + [f"- Reader {n} suggests {a['most_useful_change']}" for n, a in ok.items()]
    return "\n".join(L) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--report", required=True); p.add_argument("--reply", required=True)
    p.add_argument("--manuscript", required=True); p.add_argument("--appendix")
    p.add_argument("--out", required=True); p.add_argument("--readers", type=int, default=3)
    p.add_argument("--role", choices=list(TASK), default="reviewer")
    p.add_argument("--model"); p.add_argument("--timeout", type=int, default=900)
    a = p.parse_args()
    exe = shutil.which("claude")
    if not exe:
        sys.exit("The claude command is not available. Open a new session without memory, give it only these files, and ask for the same form.")
    rd = lambda f: pathlib.Path(f).read_text(encoding="utf-8-sig") if f else ""
    text = prompt(a.role, [("previous_report", rd(a.report)), ("authors_reply", rd(a.reply)),
                           ("revised_manuscript", rd(a.manuscript)), ("appendix", rd(a.appendix))])
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=min(a.readers, 4)) as ex:
        answers = list(ex.map(lambda _: one(exe, a.role, text, a.model, a.timeout), range(a.readers)))
    for i, ans in enumerate(answers, 1):
        (out / f"{a.role}_{i}.json").write_text(json.dumps(ans, ensure_ascii=False, indent=1), encoding="utf-8")
    s = summary(out.name, a.role, answers)
    (out / f"summary_{a.role}.md").write_text(s, encoding="utf-8")
    print(s)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
