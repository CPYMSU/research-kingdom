import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from revision_scope import run, normalize, pattern


def wrap(xml):
    return ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            +xml+'</w:document>')


def para(text, style="Normal"):
    return (f'<w:p><w:pPr><w:pStyle w:val="{style}"/></w:pPr>'
            f'<w:r><w:t>{text}</w:t></w:r></w:p>')


class ScopeTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.old = self.root/"earlier.md"
        self.old.write_text("Old route simulation\nTransfer totals", encoding="utf8")
        self.answer = self.root/"letter.docx"
        self.new = self.root/"paper.docx"
        self.save_reply()
        self.save_paper()
        source = dict(path=self.old.name, sha256=hashlib.sha256(self.old.read_bytes()).hexdigest())
        self.request = dict(id="B", history="Prior source", reason="Reviewer asks what the units count",
                            aliases=["transfer counts","transfer totals"], basis="reviewer",
                            required={"paper":["body"],"answer":["body"]})
        self.held = dict(id="A", history="Held in revision", reason="Different question",
                         aliases=["old route simulation", "ORS"], basis="internal")
        self.plan = dict(sources=dict(earlier=source), outputs=dict(paper=dict(path=self.new.name),
                         answer=dict(path=self.answer.name, skip_styles=["Quotation"])),
                         items=[self.held,self.request])

    def save_reply(self, body="Transfer counts"):
        with ZipFile(self.answer, "w") as z:
            z.writestr("word/document.xml", wrap(para("Transfer totals?", "Quotation")+para(body)))

    def save_paper(self, addition="", extra=None):
        with ZipFile(self.new, "w") as z:
            text="Trans</w:t></w:r><w:r><w:t>fer‑counts"
            z.writestr("word/document.xml", wrap(para(text)+addition))
            for part, xml in (extra or {}).items():
                z.writestr("word/"+part+".xml", wrap(xml))
            z.writestr("word/media/fig.png", b"image requires manual inspection")

    def test_allowed_reply_and_pinned_history(self):
        result=run(self.plan,self.root)
        self.assertEqual(result["problems"], [])
        self.assertTrue(result["matches"]["A"]["earlier"])
        self.assertEqual(result["files"]["paper"]["inspect_manually"], ["word/media/fig.png"])
        self.old.write_text("Another source")
        with self.assertRaisesRegex(ValueError,"different version"):
            run(self.plan,self.root)

    def test_disappearance_and_inadvertent_return(self):
        self.save_reply("Addressed.")
        self.save_paper(para("Old route simulation", "FigureCaption")+
                        "<w:tbl><w:tr><w:tc>"+para("ORS")+"</w:tc></w:tr></w:tbl>"+
                        '<w:p><w:r><w:drawing><meta descr="ORS"/></w:drawing></w:r></w:p>',
                        {"footnotes":para("ORS"),"header2":para("ORS"),"comments":para("ORS")})
        report=run(self.plan,self.root)
        self.assertEqual(len(report["problems"]),2)
        self.assertEqual({k for k,_ in report["matches"]["A"]["paper"]},
                         {"table","caption","drawing","note","header","comment"})
        self.assertEqual(report["matches"]["B"]["answer"], [])

    def test_formerly_held_reopened_with_reason_only_in_reply(self):
        self.save_reply("Transfer counts. ORS details.")
        with self.assertRaises(ValueError):
            self.held["required"]={"answer":["body"]}
            run(self.plan,self.root)
        self.held.update(basis="reviewer",reason="A new question explicitly asks about the omitted comparison.")
        self.assertFalse(run(self.plan,self.root)["problems"])
        self.save_paper(para("ORS"))
        self.assertTrue(run(self.plan,self.root)["problems"])

    def test_boundaries_deleted_content_and_unknown_surface(self):
        self.save_paper("<w:del>"+para("ORS")+"</w:del>"+para("counselors"))
        self.assertFalse(run(self.plan,self.root)["problems"])
        self.assertTrue(pattern(["轉乘人次"]).search(normalize("說明轉乘人次差異")))
        self.request["required"]["paper"]=["typo"]
        with self.assertRaises(ValueError):
            run(self.plan,self.root)


if __name__ == "__main__":
    unittest.main()
