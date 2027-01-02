"""Check academic functions, reader evidence and unresolved findings in private revisions.

The verifier checks the record. The reviewers judge what the text establishes.
Each artifact has its own history directory and stable identity.
"""
import argparse
import opportunities
import hashlib
import json
from pathlib import Path
import re

import academic_records as records
import author_review as coverage
import reading_path
import sentence_check


SCHEMA = "research-kingdom/delivery/1"
OPENING = ("TITLE", "RELEVANCE", "RESEARCH_PROBLEM")
UNFINISHED = ("open", "deferred", "out_of_scope", "ask_author")
CLOSED = ("resolved", "refuted", "kept_by_author")
QUESTIONS = {
    "opening": [
        "What phenomenon is under study, and at what level?",
        "What makes it important to explain now?",
        "Whose decision or understanding depends on the answer?",
        "What overarching question remains unresolved?",
        "Which competing explanations or possible outcomes are at stake?",
        "How does the example motivate the wider question? Identify any connection you had to supply.",
    ],
    "whole": [
        "What question does the work address, and what is its answer?",
        "What evidence or reasoning bears most directly on it?",
        "Which distinctions are essential to interpreting that evidence?",
        "How does the explanation connect the observations to the conclusion?",
        "What counterexample, alternative or condition changes that conclusion?",
        "What can the reader now judge, and where does the argument leave a gap?",
    ],
}
UNCLEAR = ("List every sentence, heading, caption or note that you cannot use without asking the author. Give its line, quote it "
           "and say what is missing, such as who acts, what a comparison is made with, what a number counts, what a code stands "
           "for or how the sentence follows from the one before. Return an empty list only if you found none.")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate key: {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_pairs)


def store(path, obj):
    data = json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    with path.open("x", encoding="utf-8") as stream:
        stream.write(data)


def digest(data):
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def mapping(value, label):
    require(isinstance(value, dict), f"Expected an object for {label}")
    return value


def text(value, label):
    require(coverage.specific(value), f"Give a specific answer for {label}")
    return value.strip()


def exact_keys(value, expected, label):
    actual = set(mapping(value, label))
    delta = sorted(actual ^ set(expected))
    require(not delta, f"{label} missing or unexpected entries: {delta}")


def file_at(folder, name):
    require(records.has_text(name), "Missing file reference")
    path = (folder / name).resolve(strict=True)
    require(path.is_file() and path.stat().st_size, f"Empty input: {path}")
    return path


def standard_questions():
    catalog = records.read_index(records.ASSETS / "INDEX.json")
    result = {}
    for field in catalog["fields"]:
        path = records.ASSETS.parents[1] / "references" / "academic-fields" / field["standard"]
        section = path.read_text(encoding="utf-8").partition("## Review questions")[2].split("##")[0]
        prompts = [s[2:].strip() for s in section.splitlines() if s.startswith("- ")]
        require(prompts, f"Missing review questions in {path}")
        result[field["id"]] = prompts
    return result


def history(folder):
    """Read each sealed result, including candidates. Reject forks and edited receipts."""
    previous = None
    for n, path in enumerate(sorted(folder.glob("round-*.json")), 1):
        require(path.name == f"round-{n:06d}.json", "Broken round sequence")
        envelope = read(path)
        content = envelope["record"]
        require(envelope["digest"] == digest(content), f"Altered record: {path}")
        require(content["previous"] == previous and content["round"] == n, "Broken history")
        require(content["schema"] == SCHEMA, "Unknown delivery protocol")
        previous = envelope["digest"]
        yield envelope


def anchor(lines, item, label, allowed=None):
    line = mapping(item, label).get("line")
    require(type(line) is int and 1 <= line <= len(lines), f"{label} needs an exact line")
    require(allowed is None or line in allowed, f"{label} cites a different field")
    quote = item.get("quote")
    require(records.has_text(quote) and any(c.isalnum() for c in quote)
            and quote.strip() in lines[line - 1], f"{label} quote missing at line {line}")


def cited_file(folder, item, label):
    path = file_at(folder, item["source"])
    sha, lines = coverage.inventory(path)
    anchor(lines, item, label)
    return sha


def same_finding(old, new):
    # The same pinned report may be addressed relative to a later round's folder.
    return {k: v for k, v in old.items() if k != "source"} == {
        k: v for k, v in new.items() if k != "source"}


def register(spec, folder, previous):
    """Carry all open findings automatically, including those outside the current edit."""
    issues = dict(previous.get("open", {}))
    reports = {}
    require(isinstance(spec["reviews"], list), "List the source reviews, including out-of-scope findings")
    for name in spec["reviews"]:
        sha, lines = coverage.inventory(file_at(folder, name))
        require(name not in reports, f"Duplicate review: {name}")
        reports[name] = sha
        for line, value in enumerate(lines, 1):
            if "[RK:" not in value:
                continue
            match = re.fullmatch(r".*?\[RK:([\w.-]+)\]\s+(.+)", value)
            require(match and value.count("[RK:") == 1, f"Invalid finding marker in {name}, line {line}")
            key, impact = match.groups()
            item = dict(source=name, line=line, quote=value, impact=text(impact, key), source_hash=sha)
            require(key not in issues or same_finding(issues[key], item), f"Conflicting finding ID: {key}")
            issues[key] = item
    for key, entry in mapping(spec["findings"], "findings").items():
        require(key.strip() and key == key.strip(), "Missing finding ID")
        mapping(entry, key)
        impact = text(entry["impact"], key)
        source_hash = cited_file(folder, entry, key)
        item = dict(entry, impact=impact, source_hash=source_hash)
        if key in issues:
            require(same_finding(issues[key], item), f"Cannot replace open finding {key}")
        issues[key] = item
    return issues, reports


def unmarked_reports(reports, issues, folder):
    """Surface original review paragraphs even if no editor adopted them."""
    cited = {(item["source_hash"], item["line"]) for item in issues.values()}
    unresolved = {}
    for name, sha in reports.items():
        _, lines = coverage.inventory(file_at(folder, name))
        remaining = {str(number): {"treatment": "", "basis": "", "ids": []}
                     for number in range(1, len(lines) + 1) if (sha, number) not in cited}
        if remaining:
            unresolved[name] = remaining
    return unresolved


def field_map(spec, prompts, size):
    fields = mapping(spec["fields"], "fields")
    require(fields, "Name the functions being reviewed")
    for key, lines in fields.items():
        require(key in prompts, f"Unknown field {key}")
        require(isinstance(lines, list) and all(type(i) is int and 1 <= i <= size for i in lines)
                and lines == sorted(set(lines)), f"Use increasing inventory lines for {key}")
    if (spec["kind"] != "presentation" and {"RELEVANCE", "RESEARCH_PROBLEM"} & fields.keys()):
        require(set(OPENING) <= fields.keys(), "Check opening functions together. Missing functions use []")
    if spec["scope"] == "whole":
        required = {"TITLE", "RESEARCH_AIM", "SCIENTIFIC_RESULTS", "CONCLUSION"}
        if spec["kind"] != "presentation":
            required.update(OPENING)
        require(required <= fields.keys(), f"Missing functions: {sorted(required - fields.keys())}")
        excluded = mapping(spec["excluded"], "excluded")
        exact_keys(excluded, set(prompts) - set(fields), "Excluded field reasons")
        for field, why in excluded.items():
            text(why, field)
    return fields


def check_index(path, spec, fields, artifact_hash):
    """Cross-check mapped fields even when there is no shared-text match."""
    index = records.read_index(path)
    require(index["work_id"] == spec["work_id"], "Academic index belongs to another work")
    matches = [a for a in index["deliverables"]
               if a.get("kind") == spec["kind"] and a.get("version") == spec["version"]
               and a.get("sha256") == artifact_hash]
    require(len(matches) == 1, "Pin this artifact and version once in the specified index")
    if spec["scope"] == "whole":
        missing = set(matches[0]["fields"]) - fields.keys()
        require(not missing, f"Mapped fields missing from the review: {sorted(missing)}")
    return records.file_hash(path)


def packet(stage, fields, lines, lock):
    if stage == "opening":
        ids = sorted({i for k in OPENING for i in fields[k]})
        # An introductory paragraph may also serve the object or literature discussion.
        hidden = {i for k in ("RESEARCH_AIM", "CORE_PROPOSITION", "SCIENTIFIC_RESULTS",
                              "ABSTRACT_EXPRESSION", "CONCLUSION")
                  for i in fields.get(k, [])}
        require(not hidden.intersection(ids), "Separate opening units from the aim and later fields")
    else:
        ids = range(1, len(lines) + 1)
    result = {"packet_id": digest([lock, stage]), "questions": QUESTIONS[stage],
              "text": [{"line": n, "text": lines[n-1]} for n in ids]}
    if stage == "whole":
        result["unclear"] = UNCLEAR
    return result


def new_action():
    return {"decision": "", "basis": "", "next_step": "", "owner": "", "checked_by": "",
            "evidence": {"line": None, "quote": ""}}


def run_ids(names):
    return {name.strip().casefold() for name in names}


def comparison(source, final, losses=False):
    # A diagnostic needs to be able to record a lost claim without approving it.
    result = coverage.plan(source, final)
    if losses:
        # An edit can keep the claim and still drop what makes its sentence usable.
        for pair in sentence_check.compare(*(coverage.inventory(path)[1] for path in (source, final))):
            if pair["losses"]:
                key = f"lost {', '.join(pair['losses'])} S{pair['old_unit']} F{pair['new_unit'] or '-'}"
                result["items"][key] = {"allowed": ["stated-nearby", "not-needed"], "decision": "", "basis": "",
                                        "words": pair["phrases"] + pair["undefined"] + pair["terms"]}
    for row in result["items"].values():
        row["allowed"].append("gap")
    return result


class Review:
    """Rebuild the expected plan from pinned inputs on every check."""

    def __init__(self, private_dir, spec_path):
        self.directory = private_dir
        self.folder = spec_path.parent
        self.spec = s = mapping(read(spec_path), "scope")
        for name in ("work_id", "artifact_id", "version", "coordinator_run"):
            require(records.has_text(s[name]), f"Missing {name}")
        text(s["assignment"], "assignment")
        require(isinstance(s["editor_runs"], list) and all(records.has_text(i) for i in s["editor_runs"]),
                "List the host run IDs already exposed to the draft")
        require(s["scope"] in ("scoped", "whole"), "Select scoped or whole")
        require(s["kind"] in records.ARTIFACT_KINDS, "Unknown artifact kind")
        prior = list(history(private_dir))
        self.exposed, self.editors = set(), run_ids(s["editor_runs"])
        for envelope in prior:
            past = envelope["record"]
            self.exposed.update(past.get("exposed", []))
            self.editors.update(run_ids(past["spec"]["editor_runs"]))
            self.exposed.update(row["run_id"].strip().casefold()
                                for row in past["report"]["readers"].values() if row.get("run_id"))
        last = prior[-1] if prior else {}
        self.previous = previous = last.get("record", {})
        self.identity = [s["work_id"], s["artifact_id"], s["kind"]]
        self.round = len(prior) + 1
        self.parent = last.get("digest")
        paths = {k: file_at(self.folder, s[k]) for k in ("baseline", "source", "final", "artifact")}
        pins = {k: records.file_hash(v) for k, v in paths.items()}
        if previous:
            require(previous["identity"] == self.identity, "Use this artifact's own history")
            require(previous["pins"]["final"] == pins["source"], "Source must continue the last sealed round")
            require(previous["pins"]["baseline"] == pins["baseline"], "Preserve the author baseline")
        self.lines = coverage.inventory(paths["final"])[1]
        if paths["artifact"].suffix.lower() == ".txt":
            require(coverage.inventory(paths["artifact"])[1] == self.lines,
                    "Reconcile the inventory against the delivered text")
        self.baseline = coverage.inventory(paths["baseline"])[1]
        prompts = standard_questions()
        self.fields = fields = field_map(s, prompts, len(self.lines))
        if s.get("index"):
            pins["index"] = check_index(file_at(self.folder, s["index"]), s, fields, pins["artifact"])
        self.skims = {}
        self.initial = {}
        require(bool(s.get("layout")) == bool(s.get("impressions")),
                "A page map and first reading belong together")
        if s.get("layout"):
            page_map = file_at(self.folder, s["layout"])
            render = file_at(self.folder, s.get("render") or s["artifact"])
            if paths["artifact"].suffix.lower() == ".pdf":
                require(render == paths["artifact"], "Use the delivered PDF for page reading")
            elif paths["artifact"].suffix.lower() in {".docx", ".pptx", ".doc", ".ppt", ".odp", ".odt"}:
                require(render != paths["artifact"], "Supply a separate fixed rendering of the editable artifact")
            layout = read(page_map)
            if "docx_sha256" in layout and paths["artifact"].suffix.lower() == ".docx":
                require(layout["docx_sha256"] == pins["artifact"], "Stale Word formatting in the reading map")
            self.skims = reading_path.skim(paths["final"], render, layout)
            initial = file_at(self.folder, s["impressions"])
            self.initial = read(initial)
            reading_path.check_impressions(self.skims, self.initial)
            pins.update(layout=records.file_hash(page_map), render=records.file_hash(render),
                        impressions=records.file_hash(initial))
        elif s["scope"] == "whole" and paths["artifact"].suffix.lower() in {
                ".pdf", ".doc", ".docx", ".odt", ".ppt", ".pptx", ".odp"}:
            raise ValueError("Reconcile the rendered page map for whole paginated work")
        self.pins = pins
        self.issues, pins["reviews"] = register(s, self.folder, previous)
        self.exposed.update(run_ids([s["coordinator_run"], *s["editor_runs"]]))
        if self.initial:
            self.exposed.add(self.initial["reader"].strip().casefold())
        self.lock = digest([SCHEMA, s, pins, self.parent, self.issues, prompts, QUESTIONS, UNCLEAR])
        comparisons = {"source": comparison(paths["source"], paths["final"], losses=True)}
        if pins["baseline"] != pins["source"]:
            comparisons["baseline"] = comparison(paths["baseline"], paths["final"])
        self.packets = {}
        if set(OPENING) <= fields.keys():
            self.packets["opening"] = packet("opening", fields, self.lines, self.lock)
        if s["scope"] == "whole":
            self.packets["whole"] = packet("whole", fields, self.lines, self.lock)
        self.plan = {
            "lock": self.lock, "comparisons": comparisons,
            "fields": {key: {"evidence": {"line": None, "quote": ""},
                             "answers": dict.fromkeys(prompts[key], ""),
                             "effect_on_argument": "", "verdict": "", "gaps": []} for key in fields},
            "readers": {stage: {"run_id": "", "fresh": False, "packet_only": False, "unavailable": "",
                                "reply": "", "reply_sha256": "", "comparison": "", "gaps": [],
                                **({"unclear": []} if stage == "whole" else {})}
                        for stage in self.packets},
            "decisions": {key: new_action() for key in self.issues},
            "unmarked": unmarked_reports(pins["reviews"], self.issues, self.folder),
            "new_findings": {},
            "sentences": self.sentences(coverage.inventory(paths["source"])[1]),
            "pages": {p: {"leads": {str(n): "" for n in reading_path.prose_lines(units)},
                          "after_reading": "", "gaps": []}
                      for p, units in self.skims.items() if reading_path.prose_lines(units)},
            "synthesis": {"whole_question": "", "stakes": "", "fit_to_aim": "",
                          "baseline_evidence": {"line": None, "quote": ""},
                          "reasoning_retained_or_lost": "", "rendering": "", "lead_sequence": "",
                          "findings_reconciled": "", "gaps": []},
        }
        if self.skims:
            # A writer can earn the reader's attention on one page and answer the
            # question much later. Do not demand a novelty statement in every lead.
            self.plan["craft"] = {
                "entry": {"line": None, "quote": ""},
                "payoff": {"line": None, "quote": ""},
                "disciplinary_relationship": "", "what_the_work_adds": "",
                "editorial_choice": "", "gaps": []}

    def sentences(self, before):
        """List the sentences to repair or explain. A scoped round covers the paragraphs it changed."""
        known = self.spec.get("known_terms", [])
        require(isinstance(known, list) and all(records.has_text(term) for term in known), "List known terms")
        answered = self.previous.get("report", {}).get("sentences", {})
        return {item["id"]: {"line": item["unit"], "quote": item["quote"], "look_at": item["detail"],
                             "reason": answered.get(item["id"], {}).get("reason", ""), "gaps": []}
                for item in sentence_check.scan(self.lines, known)
                if (self.spec["scope"] == "whole" or self.lines[item["unit"] - 1] not in before)
                and not (self.spec["kind"] == "presentation" and item["kind"] == "clipped-run")}

    def craft(self, row, gaps):
        exact_keys(row, self.plan["craft"], "Reading and writing judgment")
        gaps(row, "Reading and writing judgment")
        leads = {unit["line"]: unit["lead"] for page in self.skims.values() for unit in page
                 if unit["role"] in {"page_start", "focus", "lead"}}
        anchor(self.lines, row["entry"], "Disciplinary entrance", leads)
        require(row["entry"]["quote"].strip() in leads[row["entry"]["line"]],
                "Quote the actual lead that sets the reader's expectation")
        # Permit a result in a table, proof or subsequent paragraph. When missing,
        # keep the actual entrance and require a finding instead of inventing a result.
        payoff = mapping(row["payoff"], "Passage that answers the reader")
        if payoff.get("line") is None and not payoff.get("quote"):
            require(row["gaps"], "Register the missing contribution")
        else:
            anchor(self.lines, payoff, "Passage that answers the reader")
        judgments = set()
        for key in ("disciplinary_relationship", "what_the_work_adds", "editorial_choice"):
            value = coverage.normal(text(row[key], key))
            require(value not in judgments, "Distinguish the discipline, the contribution and the writing choice")
            judgments.add(value)

    def reconcile(self, report):
        blocks = report["unmarked"]
        exact_keys(blocks, self.plan["unmarked"], "Original reviews")
        for name, lines in blocks.items():
            exact_keys(lines, self.plan["unmarked"][name], name)
            for number, row in lines.items():
                label = f"{name} review line {number}"
                text(mapping(row, label)["basis"], label)
                ids = row["ids"]
                require(isinstance(ids, list) and all(k in report["decisions"] for k in ids), label)
                require((row["treatment"] == "context" and not ids) or
                        (row["treatment"] == "linked" and ids),
                        f"Route substantive items or explain context in {label}")

    def decisions(self, report):
        open_items, evidence_files = {}, {}
        known = self.issues
        added = mapping(report["new_findings"], "New findings")
        require(not set(added).intersection(known), "Cannot replace a registered finding")
        for key, entry in added.items():
            require(key.strip() and key == key.strip(), "Use stable finding IDs")
            anchor(self.lines, entry, key)
            text(entry["impact"], key)
        expected = {**known, **{key: dict(value, source_hash=self.pins["final"],
                                          source=self.spec["final"]) for key, value in added.items()}}
        choices = report["decisions"]
        exact_keys(choices, expected, "Disposition ledger")
        for key, issue in expected.items():
            row = mapping(choices[key], key)
            status = row["decision"]
            text(row["basis"], key)
            if status in UNFINISHED:
                text(row["owner"], key)
                text(row["next_step"], key)
                if status == "ask_author":  # show the author the sentence as it now stands
                    anchor(self.lines, row["evidence"], key)
                open_items[key] = issue
            else:
                require(status in CLOSED, f"Unresolved decision: {key}")
                require(key not in added, f"Recheck new gap {key} on the corrected version")
                anchor(self.lines, row["evidence"], key)
                if status == "kept_by_author":
                    require("support" in row, f"Cite the author's own words for keeping {key}")
                else:
                    checker = row.get("checked_by")
                    require(records.has_text(checker) and not run_ids([checker]) & self.editors,
                            f"Name in checked_by a reader who edited no version of the text before closing {key}")
                if "support" in row:
                    evidence_files[key] = cited_file(self.folder, row["support"], key)
                if key in self.previous.get("open", {}) and status == "resolved":
                    require(self.previous["pins"]["final"] != self.pins["final"],
                            f"An unchanged draft cannot demonstrate a text repair: {key}")
                require(coverage.normal(row["basis"]) not in {
                    "outofscope", "outsidescope", "deferred", "不在範圍內", "超出範圍", "超出范围"
                }, f"Scope cannot close {key}")
        return open_items, evidence_files

    def readers(self, rows, gaps):
        runs = set(self.exposed)
        pending = dict(self.previous.get("pending_readers", {}))
        exact_keys(rows, self.packets, "Reader stages")
        for stage, packet_data in self.packets.items():
            row = mapping(rows[stage], stage)
            text(row["comparison"], f"{stage} comparison")
            gaps(row, stage)
            if row.get("unavailable"):
                pending[stage] = text(row["unavailable"], stage)
                require(not any(row.get(k) for k in ("reply", "run_id", "reply_sha256", "fresh", "packet_only")),
                        "An unavailable reader cannot supply a reply")
                continue
            run = text(row["run_id"], stage).casefold()
            require(row["fresh"] is True and row["packet_only"] is True and run not in runs,
                    f"Use a fresh isolated reader for {stage}")
            runs.add(run)
            reply = file_at(self.folder, row["reply"])
            require(row["reply_sha256"] == records.file_hash(reply), f"Changed response for {stage}")
            result = mapping(read(reply), stage)
            require(result["packet_id"] == packet_data["packet_id"], f"Stale response for {stage}")
            answers = result["answers"]
            require(isinstance(answers, list) and len(answers) == len(QUESTIONS[stage]),
                    f"Missing answers for {stage}")
            allowed = {unit["line"] for unit in packet_data["text"]}
            readings = set()
            for answer in answers:
                normalized = coverage.normal(text(mapping(answer, stage)["answer"], stage))
                require(normalized not in readings, f"Duplicate reading for {stage}")
                readings.add(normalized)
                require(type(answer["recoverable"]) is bool, f"Record recoverability for {stage}")
                if not answer["recoverable"]:
                    require(row["gaps"], f"Unreported gap from {stage} reader")
                if answer["recoverable"] or answer.get("line") is not None or answer.get("quote"):
                    anchor(self.lines, answer, stage, allowed)
            if stage == "whole":
                self.unclear(result.get("unclear"), row.get("unclear"), gaps)
            pending.pop(stage, None)
        return pending

    def unclear(self, listed, answers, gaps):
        """Route each sentence the independent reader could not use."""
        require(isinstance(listed, list), "The reader's reply needs the list `unclear`, even when it is empty")
        require(isinstance(answers, list) and len(answers) == len(listed),
                f"Answer in `unclear` each of the {len(listed)} sentences the reader could not use")
        for item, answer in zip(listed, answers):
            anchor(self.lines, mapping(item, "Unclear sentence"), "Unclear sentence")
            text(item["missing"], "What the reader was missing")
            label = f"Unclear sentence at line {item['line']}"
            gaps(mapping(answer, label), label)
            if not answer["gaps"]:
                shown = mapping(answer.get("evidence"), label)
                anchor(self.lines, shown, label)
                require(coverage.normal(shown["quote"]) != coverage.normal(item["quote"]),
                        f"{label}: link an open finding or quote where this document supplies what was missing")

    def verify(self, report):
        exact_keys(report, self.plan, "Review")
        require(report["lock"] == self.lock, "Stale scope, sources, findings, standards or history")
        exact_keys(report["comparisons"], self.plan["comparisons"], "Version comparisons")
        for name, expected in self.plan["comparisons"].items():
            coverage.check(expected, report["comparisons"][name])
        outstanding, evidence_files = self.decisions(report)
        self.reconcile(report)

        def gaps(row, label):
            links = row["gaps"]
            require(isinstance(links, list) and all(isinstance(k, str) and k in outstanding for k in links),
                    f"Link {label} to open finding IDs")

        exact_keys(report["sentences"], self.plan["sentences"], "Sentences")
        for key, row in report["sentences"].items():
            gaps(row, key)
            line = self.plan["sentences"][key]["line"]
            require(row["gaps"] or coverage.specific(row.get("reason")),
                    f"Repair the sentence at line {line}, link it to an open finding or say why a reader can use it: {key}")

        for group in report["comparisons"].values():
            for item, row in group["items"].items():
                if row["decision"] == "gap":
                    gaps(row, item)
                    require(row["gaps"], f"Link unresolved comparison {item} to a finding")

        exact_keys(report["fields"], self.fields, "Academic functions")
        seen = {}
        for field, lines in self.fields.items():
            row = mapping(report["fields"][field], field)
            gaps(row, field)
            require(row.get("verdict") == ("gap" if row["gaps"] else "fulfilled"),
                    f"Record a verdict and link each gap in {field}")
            if lines:
                anchor(self.lines, row["evidence"], field, lines)
            else:
                require(row["gaps"], f"Unlocated function: {field}")
            expected = self.plan["fields"][field]["answers"]
            exact_keys(row["answers"], expected, field)
            for answer in [*row["answers"].values(), row["effect_on_argument"]]:
                key = coverage.normal(text(answer, field))
                require(key not in seen, f"Duplicated judgment for {field} and {seen.get(key)}")
                seen[key] = field

        summary = report["synthesis"]
        exact_keys(summary, self.plan["synthesis"], "Synthesis")
        anchor(self.baseline, summary["baseline_evidence"], "Author baseline")
        summary_items = set()
        for label in set(summary) - {"baseline_evidence", "gaps"}:
            statement = coverage.normal(text(summary[label], label))
            require(statement not in summary_items, "Distinguish the synthesis judgments")
            summary_items.add(statement)
        gaps(summary, "synthesis")
        exact_keys(report["pages"], self.plan["pages"], "Page readings")
        impressions = {coverage.normal(item["first_impression"])
                       for item in self.initial.get("pages", {}).values()}
        for page, entry in report["pages"].items():
            gaps(entry, f"page {page}")
            exact_keys(entry["leads"], self.plan["pages"][page]["leads"], f"Leads on page {page}")
            for line, role in entry["leads"].items():
                require(role in reading_path.LEAD_ROLES, f"Review paragraph {line} on page {page}")
                if role == "repair":
                    require(entry["gaps"], f"Register the repair to lead {line}")
            observation = coverage.normal(text(entry["after_reading"], f"page {page} in context"))
            require(observation not in impressions, f"Reused page verdict on page {page}")
            impressions.add(observation)
        if self.skims:
            self.craft(report["craft"], gaps)
        pending = self.readers(report["readers"], gaps)
        status = "CANDIDATE" if outstanding or pending else (
            "SCOPED_ONLY" if self.spec["scope"] == "scoped" else "FOR_CHAIR_REVIEW")
        return {
            "schema": SCHEMA, "identity": self.identity, "version": self.spec["version"],
            "round": self.round, "previous": self.parent, "pins": self.pins,
            "scope": self.spec["scope"], "assignment": self.spec["assignment"],
            "delivery": status, "fields": list(self.fields), "open": outstanding,
            "pending_readers": pending,
            "support": evidence_files, "exposed": sorted(self.exposed),
            "manual_sources": {key: self.issues[key]["source_hash"] for key in self.spec["findings"]},
            "next": {key: report["decisions"][key] for key in outstanding},
        }

    def seal(self, report):
        result = self.verify(report)
        content = dict(result, spec=self.spec, report=report)
        self.directory.mkdir(exist_ok=True, parents=True)
        dest = self.directory / f"round-{self.round:06d}.json"
        store(dest, {"digest": digest(content), "record": content})
        return result


def current(directory, spec_path):
    """Check the actual handoff file and original inputs again after assembly."""
    trail = list(history(directory))
    require(trail, "No sealed review")
    record = trail[-1]["record"]
    spec = read(spec_path)
    require(spec == record["spec"], "Supply the scope of the most recent round")
    for key in ("baseline", "source", "final", "artifact", "index", "layout", "render", "impressions"):
        if key in record["pins"]:
            path = file_at(spec_path.parent, spec.get(key) or spec["artifact"])
            require(records.file_hash(path) == record["pins"][key], f"File changed after review: {key}")
    for name, sha in record["pins"]["reviews"].items():
        require(records.file_hash(file_at(spec_path.parent, name)) == sha, f"Changed review: {name}")
    for item in record["report"]["readers"].values():
        if not item.get("unavailable"):
            require(records.file_hash(file_at(spec_path.parent, item["reply"])) == item["reply_sha256"],
                    "Changed reader reply")
    for key, item in spec["findings"].items():
        require(cited_file(spec_path.parent, item, key) == record["manual_sources"][key],
                f"Changed source for finding {key}")
    for key, sha in record.get("support", {}).items():
        evidence = record["report"]["decisions"][key]["support"]
        require(cited_file(spec_path.parent, evidence, key) == sha,
                f"Changed evidence for decision {key}")
    return {k: v for k, v in record.items() if k not in ("report", "spec")}


def template():
    return {
        "work_id": "", "artifact_id": "", "kind": "autoreferat", "version": "",
        "scope": "whole", "assignment": "", "coordinator_run": "", "editor_runs": [], "known_terms": [],
        "baseline": "", "source": "", "final": "", "artifact": "",
        "layout": "", "render": "", "impressions": "", "index": "",
        "reviews": [], "findings": {}, "fields": {k: [] for k in standard_questions()}, "excluded": {},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("init").add_argument("spec", type=Path)
    for action in ("plan", "packet", "check", "seal", "status"):
        command = sub.add_parser(action)
        command.add_argument("history", type=Path, help="Stable private directory for this artifact")
        command.add_argument("spec", type=Path, help="Scope and sources for this round")
        if action == "packet":
            command.add_argument("stage", choices=tuple(QUESTIONS))
        if action != "status":
            command.add_argument("file", type=Path, help="New plan/packet, or completed review for check/seal")
    args = parser.parse_args(argv)
    try:
        if args.action == "init":
            store(args.spec, template())
            return 0
        if args.action == "status":
            result = current(args.history, args.spec)
        else:
            review = Review(args.history, args.spec)
        if args.action == "plan":
            store(args.file, review.plan)
            result = {"delivery": "PENDING", "findings": review.issues,
                      "reader_stages": list(review.packets)}
        elif args.action == "packet":
            require(args.stage in review.packets, "Reader stage outside declared scope")
            store(args.file, review.packets[args.stage])
            result = {"packet": str(args.file), "delivery": "PENDING"}
        elif args.action in ("check", "seal"):
            report = read(args.file)
            result = review.seal(report) if args.action == "seal" else review.verify(report)
            result["sealed"] = args.action == "seal"
            if args.action == "seal":
                opportunities.handoff(args.file, review.pins["artifact"], "Delivery review", result["delivery"])
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        parser.exit(2, f"INCOMPLETE: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["delivery"] == "CANDIDATE" else 0


if __name__ == "__main__":
    raise SystemExit(main())
