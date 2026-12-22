"""Review recorded dependencies. No scores, manuscript edits or automatic truth judgments."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

STATES = ("supported", "conditional", "unresolved", "contradicted")


def named(s):
    return isinstance(s, str) and bool(s.strip())


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def evaluate(data):
    require(isinstance(data, dict) and isinstance(data.get("claims"), list), "Need claims")
    nodes = {}
    families = defaultdict(set)
    for row in data["claims"]:
        require(isinstance(row, dict) and named(row.get("id")), "Need a claim ID")
        key = row["id"]
        require(key not in nodes, f"Repeated ID {key}")
        require(all(named(row.get(k)) for k in ("text", "reason")), f"{key}: supply text and reason")
        require(row.get("status") in STATES, f"{key}: invalid status")
        if row["status"] == "conditional":
            require(named(row.get("assumption")), f"{key}: state the assumption")
        routes = row.get("requires", [])
        require(isinstance(routes, list), f"{key}: requires must be a list of routes")
        for group in routes:
            require(isinstance(group, list) and group and all(map(named, group)),
                    f"{key}: each route needs prerequisite IDs")
            require(len(group) == len(set(group)), f"{key}: duplicate premise in one route")
        sources = row.get("evidence", [])
        require(isinstance(sources, list), f"{key}: evidence must be a list")
        if (not routes and row["status"] == "supported") or row["status"] == "contradicted":
            require(sources, f"{key}: cite the evidence")
        for e in sources:
            require(isinstance(e, dict) and named(e.get("family")) and named(e.get("locator")),
                    f"{key}: evidence needs family and locator")
            families[e["family"]].add(key)
        if routes or key == data.get("root"):
            require(named(row.get("challenge")), f"{key}: record a challenge, limit or failed check")
        nodes[key] = row
    root = data.get("root")
    require(named(root) and root in nodes, "Unknown root claim")
    seen, active = {}, set()

    def trace(key):
        require(key in nodes, f"Unknown prerequisite {key}")
        require(key not in active, f"Circular argument at {key}")
        if key in seen:
            return seen[key]
        active.add(key)
        row = nodes[key]
        paths = []
        for group in row.get("requires", []):
            prior = [trace(k) for k in group]
            blocked = [r["id"] for r in prior if r["status"] in STATES[2:]]
            state = "unresolved" if blocked else (
                "conditional" if any(r["status"] == "conditional" for r in prior) else "supported")
            paths.append({"all_of": group, "status": state, "blocked_by": blocked,
                          "required_depth": 1 + max(r["required_depth"] for r in prior),
                          "depth": None if blocked else 1 + max(r["depth"] for r in prior)})
        # A failed derivation does not refute its conclusion. Respect direct contrary evidence.
        direct = row["status"]
        usable = [p for p in paths if p["depth"] is not None]
        if not paths:
            result, depth = direct, 0
        elif not usable:
            result, depth = "unresolved", None
        else:
            absolute = [p for p in usable if p["status"] == "supported"]
            result = "supported" if absolute else "conditional"
            depth = min(p["depth"] for p in (absolute or usable))
        result = STATES[max(STATES.index(result), STATES.index(direct))]
        active.remove(key)
        record = dict(id=key, text=row["text"], status=result, recorded=direct,
                      required_depth=min((p["required_depth"] for p in paths), default=0),
                      depth=depth if result in STATES[:2] else None, routes=paths,
                      reason=row["reason"], evidence=row.get("evidence", []))
        for field in ("assumption", "challenge"):
            if field in row:
                record[field] = row[field]
        seen[key] = record
        return record

    head = trace(root)
    require(len(seen) == len(nodes), f"Unlinked claims: {sorted(nodes.keys() - seen.keys())}")
    return {"root": root, "status": head["status"], "depth": head["depth"],
            "required_depth": head["required_depth"],
            "claims": seen, "shared_families": {k: sorted(v) for k, v in families.items() if len(v) > 1},
            "review": [k for k, r in seen.items() if r["status"] != "supported"]}


def main():
    # Piped Windows consoles may default to a legacy local code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("map", type=Path)
    parser.add_argument("--require-supported", action="store_true")
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.map.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(args.require_supported and result["status"] != "supported")


if __name__ == "__main__":
    sys.exit(main())
