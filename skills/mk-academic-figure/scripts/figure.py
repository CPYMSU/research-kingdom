"""Local evidence checks, rendering and sealed figure reading. Python 3.10+."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

LEVELS = ("description", "association", "causal")
SIGNS = ("higher", "lower", "same", "mixed", "unclear")
INTERVALS = ("excludes", "includes", "mixed", "none", "unclear")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, obj):
    with path.open("x", encoding="utf-8") as out:
        json.dump(obj, out, ensure_ascii=False, indent=2, allow_nan=False)


def fields(obj, keys):
    for key in keys.split():
        require(isinstance(obj.get(key), str) and obj[key].strip(), key)


def codes(obj):
    for key, options in zip(("direction", "interval", "level"), (SIGNS, INTERVALS, LEVELS)):
        require(obj.get(key) in options, key)


def compute(folder):
    m = read(folder / "manifest.json")
    states = folder / "states.csv"
    require(m["status"] == "ok" and not m["required_missing"] and
            sha(states) == m["states_sha256"], "compute failed or data changed")
    with states.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == "exporter importer hs6 year direction".split(), "state schema")
        rows = list(reader)
    keys = {(r["exporter"], r["importer"], r["hs6"], r["year"]) for r in rows}
    counts = Counter(r["direction"] for r in rows)
    require(len(keys) == len(rows) == m["eligible"] > 0 and
            len(rows) + sum(m["excluded"].values()) == m["rows"] and
            set(counts) <= {"-1", "0", "1"} and
            {k: counts[k] for k in ("-1", "0", "1")} == m["counts"], "sample/count mismatch")
    return m, [(label, counts[k], None, None) for k, label in
               zip(("-1", "0", "1"), ("Decrease", "Unchanged", "Increase"))]


def estimates(path, c):
    require(sha(path) == c["source_sha256"], "source changed")
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == "label estimate low high sample n unit".split(), "estimate schema")
        rows = list(reader)
    data = []
    for r in rows:
        require(r["sample"] == c["sample"] and r["unit"] == c["unit"] and
                int(r["n"]) == c["n"] > 0, "sample, denominator or unit mismatch")
        x, lo, hi = (float(r[k]) for k in ("estimate", "low", "high"))
        require(all(map(math.isfinite, (lo, x, hi))) and lo <= x <= hi, "estimate/interval")
        data.append((r["label"].strip(), x, lo, hi))
    require(data and len({r[0] for r in data if r[0]}) == len(data), "empty/duplicate label")
    return data


def render(data, c, out):
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    mpl.rcParams.update({"font.size": 8, "pdf.fonttype": 42, "svg.fonttype": "none",
                         "text.parse_math": False, "axes.spines.top": False,
                         "axes.spines.right": False, "text.usetex": False})
    width = c["width_mm"]
    require(70 <= width <= 210 and len(data) <= 24, "split panels or revise size")
    fig, ax = plt.subplots(figsize=(width/25.4, 1.0 + .32*len(data)), layout="constrained")
    baseline = c["null"]
    require(math.isfinite(baseline), "null")
    ax.axvline(baseline, color="#555555", ls="--", lw=.8)
    for i, (_, x, lo, hi) in enumerate(data):
        if lo is None:
            ax.barh(i, x, height=.54, color="#15627C")
        else:
            ax.errorbar(x, i, xerr=[[x-lo], [hi-x]], fmt="o", ms=4,
                        color="#15627C", lw=1.2, capsize=2)
    ax.set_yticks(range(len(data)), [r[0] for r in data])
    ax.invert_yaxis()
    ax.set_xlabel(c["unit"])
    ax.grid(axis="x", alpha=.2)
    ax.set_axisbelow(True)
    if data[0][2] is None:
        from matplotlib.ticker import MaxNLocator
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    fig.canvas.draw()
    require(ax.get_window_extent().width > fig.bbox.width*.42, "labels crowd out data")
    for group in ([t for t in ax.get_xticklabels() if ax.get_xlim()[0] <= t.get_position()[0] <= ax.get_xlim()[1]], ax.get_yticklabels()):
        boxes = [t.get_window_extent() for t in group if t.get_visible()]
        require(all(fig.bbox.contains(b.x0, b.y0) and fig.bbox.contains(b.x1, b.y1)
                    and not b.overlaps(d) for i, b in enumerate(boxes)
                    for d in boxes[i+1:] + [ax.xaxis.label.get_window_extent()]),
                "tick collision or clipping")
    for ext in ("svg", "pdf", "png"):
        fig.savefig(out / ("figure."+ext), dpi=300)
    plt.close(fig)
    return mpl.__version__


def build(source, contract, out, panel=False, external=False, evidence=None, editable=None):
    c = read(contract)
    fields(c, "claim question observation comparison sample unit uncertainty method script alternative removal mechanism neutral")
    codes(c)
    require(c["level"] != "causal" or str(c.get("identification") or "").strip(), "identification")
    if external:
        from PIL import Image
        require(sha(source) == c["source_sha256"], "preview changed")
        fields(c, "evidence_sha256 editable_sha256")
        require(evidence and editable and sha(evidence) == c["evidence_sha256"]
                and sha(editable) == c["editable_sha256"], "external evidence or source changed")
        with Image.open(source) as im:
            im.verify()
        data = []
        write_manifest = {"external": True, "data_check": "manual_required"}
    elif panel:
        m, data = compute(source)
        require(c["level"] == "description" and c["interval"] == "none" and
                c["null"] == 0 and c["unit"] == "Observations" and
                c["n"] == m["eligible"] and c["source_sha256"] == m["states_sha256"],
                "panel contract")
        delta = data[2][1] - data[0][1]
        expected = "higher" if delta > 0 else "lower" if delta < 0 else "same"
        require(c["direction"] == expected, "increase vs decrease mismatch")
        write_manifest = m
    else:
        data = estimates(source, c)
        focal = [row for row in data if row[0] == c["focal"]]
        require(len(focal) == 1, "missing focal contrast")
        _, x, lo, hi = focal[0]
        null = c["null"]
        direction = "higher" if x > null else "lower" if x < null else "same"
        interval = "includes" if lo <= null <= hi else "excludes"
        require((direction, interval) == (c["direction"], c["interval"]), "claim vs estimate")
        write_manifest = {"source_sha256": sha(source)}
    out.mkdir(parents=True, exist_ok=False)
    write(out/"contract.json", c)
    write(out/"source.json", write_manifest)
    write(out/"plotted.json", data)
    if external:
        from PIL import Image
        with Image.open(source) as im:
            require(im.format == "PNG", "render to PNG first")
            rgba = im.convert("RGBA")
            flat = Image.new("RGB", im.size, "white")
            flat.paste(rgba, mask=rgba.getchannel("A"))
            flat.save(out/"figure.png")
        version = "external"
    else:
        version = render(data, c, out)
    (out/"definitions.txt").write_text(("Synthetic example. " if write_manifest.get("demo") else "")
                                        + c["neutral"] + "\n", encoding="utf-8")
    write(out/"lock.json", {"files": {p.name: sha(p) for p in out.iterdir()},
                            "matplotlib": version, "script": sha(Path(__file__))})
    print("Precommit lock", sha(out/"lock.json"), "before releasing any packet.")


def verify(run, lock):
    require(sha(run/"lock.json") == lock, "lock changed")
    m = read(run/"lock.json")
    require(m["script"] == sha(Path(__file__)), "script changed")
    for name, digest in m["files"].items():
        require(sha(run/name) == digest, "changed "+name)


def packet(run, lock, out):
    from PIL import Image
    verify(run, lock)
    out.mkdir(parents=True, exist_ok=False)
    with Image.open(run/"figure.png") as im:
        clean = im.convert("RGB")
        clean.info.clear()
        clean.save(out/"view.png")
    (out/"definitions.txt").write_bytes((run/"definitions.txt").read_bytes())
    print("View", sha(out/"view.png"), "definitions", sha(out/"definitions.txt"))


def compare(run, lock, responses, out):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)/"view"
        packet(run, lock, p)
        binding = [sha(p/name) for name in ("view.png", "definitions.txt")]
    c = read(run/"contract.json")
    ids, issues, records = set(), [], []
    for path in responses:
        r = read(path)
        fields(r, "session finding evidence population contrast limits rival")
        codes(r)
        sid = r["session"].strip()
        require(sid not in ids and r["binding"] == binding, "duplicate session or wrong packet")
        ids.add(sid)
        if r.get("isolated") is not True or r.get("leakage") is not False:
            issues.append([sid, "unblinded"])
        if c.get("focal") and r.get("focal") != c["focal"]:
            issues.append([sid, "different focal outcome"])
        for key in ("direction", "interval", "level"):
            if c[key] != r[key] or r[key] == "unclear":
                issues.append([sid, key, c[key], r[key]])
        records.append({"response": r, "sha256": sha(path)})
    require(len(ids) >= 2, "two independent readings required")
    report = {"lock": lock, "readings": records, "issues": issues,
              "status": "hold" if issues else "semantic_review_required"}
    write(out, report)
    print(report["status"])
    return bool(issues)


def main():
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(dest="task", required=True)
    for cmd in ("build", "panel", "external", "packet", "compare"):
        parser = sub.add_parser(cmd)
        parser.add_argument("source", type=Path)
        if cmd in ("build", "panel", "external"):
            parser.add_argument("contract", type=Path)
        else:
            parser.add_argument("lock")
        parser.add_argument("out", type=Path)
        if cmd == "external":
            parser.add_argument("evidence", type=Path)
            parser.add_argument("editable", type=Path)
        if cmd == "compare":
            parser.add_argument("responses", nargs="+", type=Path)
    a = cli.parse_args()
    if a.task in ("build", "panel", "external"):
        build(a.source, a.contract, a.out, a.task == "panel", a.task == "external",
              getattr(a, "evidence", None), getattr(a, "editable", None))
    elif a.task == "packet":
        packet(a.source, a.lock, a.out)
    else:
        return int(compare(a.source, a.lock, a.responses, a.out))


if __name__ == "__main__":
    raise SystemExit(main())
