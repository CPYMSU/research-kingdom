#!/usr/bin/env python3
"""Rehearse the next review round with readers who know nothing about your plans.

Each reader is a fresh `claude -p` session without tools, project files, skills,
CLAUDE.md or memory. It receives the reviewer's own previous report, your reply,
the revised manuscript and the appendix in one prompt, and fills in the review form.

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
RATING = ["Yes", "Can be improved", "Must be improved", "Not applicable"]
STATUS = ["resolved", "partly resolved", "not resolved"]
DECISION = ["accept", "minor revision", "major revision", "reject"]
SCHEMA = {
    "type": "object",
    "properties": {
        "claim_as_read": {"type": "string", "description": "The paper's central claim as this version states it, in one sentence"},
        "ratings": {"type": "object", "properties": {k: {"type": "string", "enum": RATING} for k in ITEMS}, "required": list(ITEMS)},
        "comments": {"type": "array", "items": {"type": "object", "properties": {
            "id": {"type": "string", "description": "Number of the earlier comment"},
            "status": {"type": "string", "enum": STATUS},
            "reason": {"type": "string", "description": "Two sentences at most"},
            "deciding_quote": {"type": "string", "description": "The sentence of the reply or manuscript that decided the status, copied exactly"}},
            "required": ["id", "status", "reason", "deciding_quote"]}},
        "new_concerns": {"type": "array", "items": {"type": "string"}},
        "recommendation": {"type": "string", "enum": DECISION},
        "most_useful_change": {"type": "string", "description": "The one change that would most improve your recommendation"},
    },
    "required": ["claim_as_read", "ratings", "comments", "new_concerns", "recommendation", "most_useful_change"],
}
SYSTEM = {
    "reviewer": "You are an economist who reviews for a peer-reviewed economics journal. You are fair, exact and hard to impress. "
                "You give credit for real changes, and you do not accept wording that covers an unsolved problem.",
    "editor": "You are the academic editor of a peer-reviewed economics journal. You decide whether a revised paper can be accepted. "
              "You weigh the reviewer's report against the authors' reply and check for yourself whether the paper says what the reply says.",
}
TASK = {
    "reviewer": "In the previous round you wrote the report below. The authors have now returned a reply and a revised manuscript. "
                "Read everything, then complete the form for this version. Judge the manuscript itself; a promise in the reply counts only if the manuscript keeps it. "
                "Go through your earlier comments one by one. Add a new concern only if it matters for the decision.",
    "editor": "Below are the reviewer's last report, the authors' reply and the revised manuscript. "
              "Read everything, then complete the form with your own judgement. For each of the reviewer's comments decide whether the authors have dealt with it, "
              "including by limiting what the paper claims. Add a new concern only if it matters for the decision.",
}


def prompt(role, parts):
    form = "\n".join(f"- {k}: {q}" for k, q in ITEMS.items())
    body = "\n\n".join(f"<{name}>\n{text.strip()}\n</{name}>" for name, text in parts if text)
    return f"{TASK[role]}\n\nThe form asks:\n{form}\nRatings: {', '.join(RATING)}.\nRecommendation: {', '.join(DECISION)}.\n\n{body}\n"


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
    ok = [a for a in answers if "error" not in a]
    L = [f"# Rehearsal: {label} ({role}, {len(ok)} of {len(answers)} readers answered)", ""]
    if not ok:
        return "\n".join(L + ["No reader answered. See the JSON files for the error."])
    L += ["| Form item | " + " | ".join(f"Reader {i+1}" for i in range(len(ok))) + " |", "|---|" + "---|" * len(ok)]
    L += [f"| {k} | " + " | ".join(a["ratings"][k] for a in ok) + " |" for k in ITEMS]
    L += ["| recommendation | " + " | ".join(a["recommendation"] for a in ok) + " |", "", "## Earlier comments", ""]
    ids = sorted({c["id"] for a in ok for c in a["comments"]}, key=lambda s: (len(s), s))
    for i in ids:
        L.append(f"### Comment {i}")
        for n, a in enumerate(ok, 1):
            for c in a["comments"]:
                if c["id"] == i:
                    L.append(f"- Reader {n}, **{c['status']}**. {c['reason']} Deciding sentence: “{c['deciding_quote']}”")
        L.append("")
    L += ["## Claim as read", ""] + [f"- Reader {n}: {a['claim_as_read']}" for n, a in enumerate(ok, 1)]
    L += ["", "## New concerns", ""] + [f"- Reader {n}: {x}" for n, a in enumerate(ok, 1) for x in a["new_concerns"]]
    L += ["", "## Most useful change", ""] + [f"- Reader {n}: {a['most_useful_change']}" for n, a in enumerate(ok, 1)]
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
