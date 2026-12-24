"""Self-test: python test_surgical.py  (needs python-docx and lxml; writes only to a temporary folder)."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import docx
from lxml import etree

HERE = Path(__file__).resolve().parent
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def make_baseline(path):
    d = docx.Document()
    d.add_heading("A Synthetic Paper Title", level=0)
    d.add_paragraph("We find that the volume of imports fell by 26.3% while unit values fell by 4.7%.")
    p = d.add_paragraph("The amplification factor is ")
    omath = etree.fromstring(
        f'<m:oMath xmlns:m="{M_NS}"><m:r><m:t>λ/δ</m:t></m:r></m:oMath>')
    p._p.append(omath)
    p.add_run(" in the first year, and the correlation was 0.21 in the following year.")
    d.add_paragraph("These results establish the mechanism beyond doubt.")
    t = d.add_table(rows=1, cols=2)
    t.cell(0, 0).text = "Episodes"
    t.cell(0, 1).text = "58/95"
    d.save(path)


def run(*args):
    r = subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def main():
    tmp = Path(tempfile.mkdtemp(prefix="surgical_test_"))
    try:
        base = tmp / "paper.docx"
        make_baseline(base)
        plan = {
            "baseline": "paper.docx",
            "baseline_sha256": hashlib.sha256(base.read_bytes()).hexdigest(),
            "comment_author": "Authors",
            "comment_date": "2026-01-01T00:00:00Z",
            "edits": [
                {"id": "E01", "items": ["R1.1"], "op": "sub", "para": "These results establish",
                 "old": "establish the mechanism beyond doubt", "new": "are consistent with the mechanism",
                 "comment": "The test compares group means. It fits the mechanism and one rival.",
                 "finding": "C01. The rival predicts the same difference in means."},
                {"id": "E02", "items": ["R3.5"], "op": "ins_after", "para": "volume of imports fell",
                 "anchor": "fell by 4.7%.", "new": " Unit values per tonne also reflect product mix.",
                 "comment": "Measurement limit stated."},
                {"id": "E03", "items": ["R2.1", "R2.3"], "op": "new_paragraph_after", "para": "These results",
                 "new": "This matters for exporters that sell durable goods.", "comment": "Motivation added."},
                {"id": "N01", "items": [], "op": "mark", "para": "amplification factor", "old": "was 0.21 in",
                 "part": "0.21", "color": "red", "comment": "Not raised; data give 0.18. Kept as submitted."},
                {"id": "E04", "items": ["ED.9"], "op": "delete", "para": "amplification factor",
                 "old": " in the first year", "comment": "Deleted as requested."},
                {"id": "E05", "items": ["R2.2"], "op": "new_table_after", "para": "This matters for exporters",
                 "caption": "<b>Table 1.</b> Robustness of the main counts.", "width": 7000, "indent": 0,
                 "rows": [["Test", "Count", "p"], ["Fuel", "153 of 178", "<0.001"], ["Durable", "58 of 95", "0.007"]],
                 "footer": "Note: one-sided tests.", "comment": "Summary table added."},
            ],
        }
        (tmp / "plan.json").write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        code, out = run(HERE / "apply_edits.py", tmp / "plan.json", "--out-dir", tmp / "out")
        assert code == 0, out
        led = tmp / "out" / "paper_revision_ledger.json"
        code, out = run(HERE / "check_revision.py", led, "--items", "R1.1", "R2.1", "R2.3", "R3.5", "ED.9", "R2.2", "R3.1")
        assert code == 0, out
        assert "R3.1" in out, "unanswered item not reported"
        with zipfile.ZipFile(tmp / "out" / "paper_revised_highlighted.docx") as z:
            assert z.read("word/document.xml").count(b"<m:oMath") == 1
            assert z.read("word/comments.xml").count(b"<w:comment ") == 6
            assert z.read("word/document.xml").count(b"</w:tbl>") == zipfile.ZipFile(base).read("word/document.xml").count(b"</w:tbl>") + 1
        # refusing to overwrite
        code, out = run(HERE / "apply_edits.py", tmp / "plan.json", "--out-dir", tmp / "out")
        assert code != 0 and "exists" in out, out
        # an unrequested text change must be rejected by the plan check
        bad = json.loads(json.dumps(plan))
        bad["edits"][0]["items"] = []
        (tmp / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
        code, out = run(HERE / "apply_edits.py", tmp / "bad.json", "--out-dir", tmp / "out2")
        assert code != 0 and "must name the review item" in out, out
        # a claim that becomes weaker needs the finding that required it; a ledger without the field gets a note
        led_old = json.loads(led.read_text(encoding="utf-8"))
        weak = json.loads(json.dumps(plan))
        del weak["edits"][0]["finding"]
        weak["edits"][2]["new"] = "Our records cannot show whether exporters noticed."
        weak["edits"][5]["para"] = "Our records cannot show"
        (tmp / "weak.json").write_text(json.dumps(weak), encoding="utf-8")
        code, out = run(HERE / "apply_edits.py", tmp / "weak.json", "--out-dir", tmp / "out3")
        assert code == 0, out
        code, out = run(HERE / "check_revision.py", tmp / "out3" / "paper_revision_ledger.json")
        assert code == 1 and "E01: the text became weaker (are consistent with)" in out, out
        assert "E03: the text became weaker (records cannot show)" in out, out
        for e in led_old["edits"]:
            del e["finding"]
        (tmp / "out" / "old_ledger.json").write_text(json.dumps(led_old), encoding="utf-8")
        code, out = run(HERE / "check_revision.py", tmp / "out" / "old_ledger.json")
        assert code == 0 and "E01: the text became weaker" in out, out
        # sabotage: an unlogged edit in the clean copy must fail the check (after re-recording its digest)
        clean = tmp / "out" / "paper_revised_clean.docx"
        with zipfile.ZipFile(clean) as z:
            entries = [(i, z.read(i.filename)) for i in z.infolist()]
        with zipfile.ZipFile(clean, "w", zipfile.ZIP_DEFLATED) as z:
            for i, data in entries:
                if i.filename == "word/document.xml":
                    data = data.replace(b"A Synthetic Paper Title", b"A Better Paper Title")
                z.writestr(i, data)
        L = json.loads(led.read_text(encoding="utf-8"))
        L["clean_sha256"] = hashlib.sha256(clean.read_bytes()).hexdigest()
        led.write_text(json.dumps(L), encoding="utf-8")
        code, out = run(HERE / "check_revision.py", led)
        assert code == 1 and "title changed" in out and "unlogged change" in out, out
        print("surgical-revision self-test: all checks passed")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
