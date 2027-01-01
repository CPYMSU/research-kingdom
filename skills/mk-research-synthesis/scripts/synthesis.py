"""Trace directed findings and compose explicitly scoped affine mechanisms."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict, deque
from itertools import combinations, product
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(obj, stream, ensure_ascii=False, allow_nan=False, indent=2)
        stream.write("\n")


def strings(obj, keys):
    for key in keys.split():
        require(isinstance(obj.get(key), str) and obj[key].strip(), key)


def number(x):
    require(type(x) in (int, float) and math.isfinite(x), "finite number required")
    return x


def unique(rows):
    require(isinstance(rows, list) and rows, "empty list")
    result = {}
    for row in rows:
        k = row["id"]
        require(re.fullmatch(r"[A-Za-z][a-zA-Z0-9_-]*", k) and k not in result, "invalid or duplicate id")
        result[k] = row
    return result


def source(path, item):
    file = (path.parent / item["file"]).resolve()
    require(file.is_relative_to(path.parent.resolve()), "source outside study directory")
    require(sha(file) == item["sha256"], "source changed: "+item["id"])
    return file


def load(path):
    book = read(path)
    strings(book, "question version")
    require(type(book["synthetic"]) is bool, "synthetic flag")
    variables = unique(book["variables"])
    for v in variables.values():
        strings(v, "meaning unit transformation level")
        for factor in v["units"].values():
            require(number(factor) > 0, "unit conversion")
        require(v["units"][v["unit"]] == 1, "canonical unit")
    papers = unique(book["studies"])
    texts = {}
    for key, p in papers.items():
        strings(p, "witness version")
        texts[key] = source(path, p).read_text(encoding="utf-8")
    findings = unique(book["findings"])
    for f in findings.values():
        strings(f, "study quote locator kind population period frequency design condition")
        require(f["quote"] in texts[f["study"]], "unlocated quote: "+f["id"])
        require(f["kind"] in ("FACT","REGULARITY","DERIVED","CONDITIONAL","EXPLORATORY","FAILED"), "kind")
        require(f["x"] in variables and f["y"] in variables, "unknown variable")
        require(type(f["sign"]) is int and f["sign"] in (-1, 0, 1), "sign")
        require(type(f["lag"]) is int and f["lag"] >= 0, "lag")
        if "model" in f:
            m = f["model"]
            require(m["form"] == "affine" and m["role"] in ("structural","association"), "unsupported model")
            strings(m, "regime derivation")
            for a, b in (("x","input_unit"), ("y","output_unit")):
                require(m[b] in variables[f[a]]["units"], "unit mismatch")
            slope = number(m["slope"])
            number(m["intercept"])
            require((slope > 0)-(slope < 0) == f["sign"], "slope contradicts sign")
            require(number(m["lower"]) <= slope <= number(m["upper"]), "slope range")
    return book, variables, papers, findings


def normalize(f, variables):
    m = f["model"]
    sx = variables[f["x"]]["units"][m["input_unit"]]
    sy = variables[f["y"]]["units"][m["output_unit"]]
    return (m["intercept"]*sy, m["slope"]*sy/sx,
            m["lower"]*sy/sx, m["upper"]*sy/sx)


def mismatch(a, b):
    return [k for k in ("population", "period", "frequency", "design") if a[k] != b[k]]


def compose(chain, variables):
    require(chain and len({f["id"] for f in chain}) == len(chain), "repeated edge")
    offset, slope, low, high, lag = 0, 1, 1, 1, 0
    for i, f in enumerate(chain):
        require(f["kind"] in ("DERIVED","CONDITIONAL"), "only explicit model restrictions compose")
        require("model" in f and f["model"]["role"] == "structural", "structural model required")
        require(not mismatch(chain[0], f), "incompatible sample, period, clock or design")
        require(f["model"]["regime"] == chain[0]["model"]["regime"], "regime mismatch")
        if i:
            require(chain[i-1]["y"] == f["x"], "broken path")
        a, b, lo, hi = normalize(f, variables)
        offset, slope = a+b*offset, b*slope
        bounds = [x*y for x, y in product((low, high), (lo, hi))]
        low, high, lag = min(bounds), max(bounds), lag+f["lag"]
    result = dict(status="conditional_algebra", intercept=offset, slope=slope,
                  sensitivity=[low, high], lag=lag, clock=chain[0]["frequency"],
                  input=chain[0]["x"], output=chain[-1]["y"],
                  conditions=[f["condition"] for f in chain])
    if result["input"] == result["output"]:
        require(lag > 0, "simultaneous loop needs a joint solver")
        result["loop"] = "contraction" if abs(slope)<1 else "noncontractive"
        result["range_contracts"] = max(abs(low),abs(high)) < 1
        if abs(slope)<1:
            result["fixed_point"] = offset/(1-slope)
    return result


def feedback(edges, outgoing):
    """Shortest return per directed edge. Keep independent alternative edges visible."""
    seen = set()
    for first in edges:
        queue = deque([(first["y"], [first])])
        visited = {first["y"]}
        while queue:
            node, path = queue.popleft()
            if node == first["x"]:
                key = tuple(sorted(f["id"] for f in path))
                if key not in seen and len({f["study"] for f in path})>1:
                    seen.add(key)
                    yield dict(edges=[f["id"] for f in path],
                               nodes=[first["x"]]+[f["y"] for f in path],
                               differences=sorted({k for f in path for k in mismatch(first,f)}),
                               conditions=[f["condition"] for f in path],
                               sign_product=math.prod(f["sign"] for f in path))
                break
            for nxt in outgoing.get(node, ()):
                if nxt["y"] not in visited:
                    visited.add(nxt["y"])
                    queue.append((nxt["y"], path+[nxt]))


def discover(path):
    book, variables, papers, findings = load(path)
    witness = {k: p["witness"] for k,p in papers.items()}
    result = dict(version=book["version"], synthetic=book["synthetic"], input_sha256=sha(path),
                  question=book["question"], status="hypotheses_only", witnesses=witness,
                  repeated_sources=[list(pair) for pair in combinations(papers,2)
                                    if papers[pair[0]]["sha256"] == papers[pair[1]]["sha256"]],
                  chains=[], tensions=[], shared_drivers=[], alternatives=[], gaps=[],
                  excluded_premises=[], models=[])
    eligible, outgoing = [], defaultdict(list)
    for f in findings.values():
        if f["kind"] in ("FAILED","EXPLORATORY"):
            result["excluded_premises"].append(dict(id=f["id"], kind=f["kind"], quote=f["quote"]))
        else:
            eligible.append(f)
            outgoing[f["x"]].append(f)
    for a,b in combinations(eligible,2):
        if a["study"] == b["study"]:
            continue
        record = dict(edges=[a["id"],b["id"]], differences=mismatch(a,b),
                      same_witness=witness[a["study"]] == witness[b["study"]])
        if a["x"] == b["x"] and a["y"] == b["y"] and a["sign"] != b["sign"]:
            result["tensions"].append(record)
        elif a["x"] == b["x"] and a["y"] != b["y"]:
            result["shared_drivers"].append(record)
        elif a["x"] != b["x"] and a["y"] == b["y"]:
            result["alternatives"].append(record)
    for a in eligible:
        for b in outgoing.get(a["y"], []):
            if a["study"] == b["study"]:
                continue
            edge = [a["id"],b["id"]]
            diffs = mismatch(a,b)
            direct = [f["id"] for f in outgoing[a["x"]] if f["y"] == b["y"] and f not in (a,b)]
            rec = dict(edges=edge, path=[a["x"],a["y"],b["y"]], differences=diffs,
                       common_source=witness[a["study"]] == witness[b["study"]],
                       conditions=[a["condition"],b["condition"]], direct_checks=direct)
            result["chains"].append(rec)
            if diffs or not direct:
                result["gaps"].append(dict(edges=edge, bridge=diffs, contrast=[a["x"],b["y"]],
                                           hypothesis="test transport" if diffs else "test net response against bypass"))
    result["feedback_candidates"] = list(feedback(eligible, outgoing))
    result["witness_loss"] = {
        group: [f["id"] for f in findings.values() if witness[f["study"]] == group]
        for group in sorted(set(witness.values()))}
    for chain in book.get("paths", []):
        require(isinstance(chain,list) and len(chain)>=2 and all(k in findings for k in chain), "path")
        rows = [findings[k] for k in chain]
        require(len({f["study"] for f in rows})>=2, "cross-study path required")
        try:
            model = compose(rows, variables)
        except ValueError as e:
            model = dict(status="blocked", reason=str(e))
        model.update(edges=chain, witnesses=sorted({witness[f["study"]] for f in rows}),
                     lost_if_removed=sorted({f["study"] for f in rows}))
        result["models"].append(model)
    result["removal"] = {k:[c["edges"] for c in result["chains"]
                            if any(findings[e]["study"] == k for e in c["edges"])] for k in papers}
    result["bridge_counts"] = Counter(field for gap in result["gaps"] for field in gap["bridge"])
    return result


def export(path, out):
    result = discover(path)
    book, variables, papers, findings = load(path)
    require(sha(path) == result["input_sha256"], "input changed")
    out.mkdir(parents=True, exist_ok=False)
    write(out/"synthesis.json", result)
    write(out/"kingdom.json", dict(question=book["question"], status="candidate",
          synthetic=book["synthetic"], sources=papers, findings=list(findings.values()),
          dependencies=result["removal"], unresolved=result["gaps"], competing=result["tensions"]))
    write(out/"compute.json", dict(synthetic=book["synthetic"], variables=list(variables.values()),
          checks=result["gaps"], conflicts=result["tensions"],
          scope="Resolve estimand, sample, split, uncertainty and permissions before execution"))
    write(out/"theory-draft.json", dict(status="unreviewed", input_sha256=result["input_sha256"],
          question=book["question"], mechanism=None, rival=None, assumptions=[], disconfirming_case=None,
          tests=[dict(path=c["edges"], retained_conditions=c["conditions"], bridge=c["differences"],
                      contrast=c["direct_checks"], observation=None, theory_predicts=None, rival_predicts=None)
                 for c in result["chains"]], loops=result["feedback_candidates"], whole_only=None))
    lines = ["# "+book["question"], "", "Synthetic teaching run" if book["synthetic"] else "Candidate review",
             "", "## Questions to test", ""]
    for rec in result["chains"]:
        x,m,y = [variables[k]["meaning"] for k in rec["path"]]
        lines.append(f"- {rec['edges']} Does {x} predict {y} through {m}? Compare with a direct path. "
                     f"Scope differences {rec['differences']}. Shared witness {rec['common_source']}.")
    for key in ("feedback_candidates","witness_loss","tensions","alternatives","shared_drivers","excluded_premises","gaps","models","removal"):
        lines += ["", "## "+key.replace("_"," ").title(), "", "~~~json",
                  json.dumps(result[key], ensure_ascii=False, indent=2), "~~~"]
    (out/"report.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print("Candidate review only. Inspect blocked paths and failed predictions.")


def panel(folder, out):
    """Verify MK Compute direction counts before handing them to Figure panel."""
    m = read(folder/"manifest.json")
    path = folder/"states.csv"
    require(m["status"] == "ok" and not m["required_missing"] and sha(path) == m["states_sha256"], "invalid run")
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == "exporter importer hs6 year direction".split(), "columns")
        rows = list(reader)
    counts = Counter(r["direction"] for r in rows)
    require(set(counts) <= {"-1","0","1"} and len(rows) == m["eligible"] > 0 and
            len(rows)+sum(m["excluded"].values()) == m["rows"] and
            len({tuple(r[k] for k in reader.fieldnames[:-1]) for r in rows}) == len(rows) and
            {k:counts[k] for k in ("-1","0","1")} == m["counts"], "panel reconciliation")
    delta = counts["1"]-counts["-1"]
    sign = "higher" if delta>0 else "lower" if delta<0 else "same"
    write(out, dict(claim=f"Eligible increases {counts['1']}, decreases {counts['-1']}.",
          question="How frequent is each direction?", observation="Exporter-importer-product-year",
          comparison="Increase count versus decrease count", sample="Adjacent observed years",
          unit="Observations", uncertainty="Sample counts only", method="Adjacent annual change",
          script="mk-research-compute/scripts/panel.py", alternative="Selection into observed pairs",
          removal="Loss of directional distribution", mechanism="Unidentified",
          neutral="Counts by direction of annual change in trade value for observed adjacent pairs.",
          direction=sign, level="description", interval="none", n=len(rows), width_mm=89,
          null=0, source_sha256=m["states_sha256"], synthetic=m["demo"],
          manifest_sha256=sha(folder/"manifest.json"), skipped=m["skipped"], exclusions=m["excluded"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["discover","panel"])
    cli.add_argument("input", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    (export if args.action == "discover" else panel)(args.input, args.out)
