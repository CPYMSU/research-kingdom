"""Check an analyst's theory record against the locked graph. No automatic acceptance."""
import argparse
from pathlib import Path
from synthesis import discover, read, write, strings, require, sha


def review(portfolio, draft):
    graph = discover(portfolio)
    d = read(draft)
    require(sha(portfolio) == d["input_sha256"] == graph["input_sha256"], "stale theory")
    strings(d, "mechanism rival disconfirming_case whole_only")
    require(d["mechanism"].strip()!=d["rival"].strip(), "same mechanism")
    require(isinstance(d["assumptions"],list) and d["assumptions"] and
            all(isinstance(x,str) and x.strip() for x in d["assumptions"]), "assumptions")
    require(d["question"] == graph["question"] and d["loops"] == graph["feedback_candidates"], "graph mismatch")
    required = {tuple(c["edges"]):c for c in graph["chains"]}
    require(len(d["tests"])==len(required), "missing chain")
    issues, carried = [], set()
    for t in d["tests"]:
        pair = tuple(t["path"])
        require(pair in required, "unknown or repeated chain")
        c = required.pop(pair)
        require(t["retained_conditions"]==c["conditions"] and t["bridge"]==c["differences"] and
                t["contrast"]==c["direct_checks"], "dropped condition, mismatch or direct test")
        strings(t,"decision reason")
        if t["decision"]=="exclude":
            continue
        require(t["decision"] in ("open","candidate"), "invalid decision")
        strings(t,"observation theory_predicts rival_predicts")
        require(t["theory_predicts"].strip()!=t["rival_predicts"].strip(), "no discriminating observation")
        if c["differences"] or t["decision"]=="open":
            issues.append([pair,"open bridge or research"])
        if c["common_source"]:
            issues.append([pair,"dependent evidence"])
        carried.update(pair)
    require(carried, "no retained cross-study mechanism")
    for k in ("tensions","excluded_premises","repeated_sources"):
        if graph[k]:
            issues.append([k,graph[k]])
    for m in graph["models"]:
        if m["status"]=="blocked" and set(m["edges"])<=carried:
            issues.append(["blocked algebra",m["edges"]])
    return dict(status="hold" if issues or graph["synthetic"] else "independent_review_required",
                      synthetic=graph["synthetic"],issues=issues,retained=sorted(carried),
                      theory_sha256=sha(draft),input_sha256=sha(portfolio))


def check(portfolio, draft, output):
    report = review(portfolio, draft)
    write(output, report)
    return int(report["status"]=="hold")


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    for key in ("portfolio","draft","output"):
        cli.add_argument(key,type=Path)
    a=cli.parse_args()
    raise SystemExit(check(a.portfolio,a.draft,a.output))
