"""RK-QD/2. Elicit competing economic mechanisms before any candidate is screened."""
import re
import unicodedata
from pathlib import Path

import discovery_records as dr

METHODS = {
    "M1": ("Q11", "雙重經濟效應",
           "Hold one event fixed. Trace two effects through different margins of the same decision. "
           "When does the weaker incentive overtake the stronger one?"),
    "M2": ("Q12", "機制自我瓦解",
           "Find what makes the initial mechanism work. Can successful operation erode that condition? "
           "Specify the replenishment or entry response that could prevent the breakdown."),
    "M3": ("Q13", "個體與整體謬誤",
           "Hold the common shock and population fixed. Verify a real private improvement, then follow "
           "shared constraints, correlated choices or displacement. Account for the change in total resources."),
    "M4": ("Q14", "資訊含義反轉",
           "Separate a change in payoffs from news about a hidden state. Who observes what before acting? "
           "Compare identical material changes with different information content."),
    "M5": ("Q15", "優勢向劣勢轉化",
           "Keep the actor and inherited asset fixed. What change makes yesterday's advantage a liability? "
           "Compare against an otherwise similar actor without that asset. Exclude simple selection."),
    "M6": ("Q16", "私人收益與社會價值背離",
           "Identify the payer, beneficiary and party able to collect. Compare private returns to net surplus "
           "under a common counterfactual. Distinguish transfers from resource gains."),
    "M7": ("Q17", "制度內生性",
           "State the rule's purpose. Let agents change participation, investment or reporting in response. "
           "How could their adaptation change the rule's effectiveness or survival?"),
    "M8": ("Q18", "動態不可逆性",
           "Restore the original external conditions. What state inherited from the intervening history might "
           "keep choices different? Separate hysteresis from delay, attrition and a permanent external change."),
}
FRAME = "location author_finding overlooked anomaly observation decision_context"
IDEA = ("status puzzle deep_question baseline changed_assumption choice force_a force_b "
        "common_contrast prediction_a prediction_b boundary falsifier stakes")
DECLINE = "status ordinary_account closed_margin missing_contrast"
TASK = ("Start from the supplied economics. Offer one plain question and a deeper question that exposes "
        "two competing forces. On the same observable comparison, explain when each wins. Separate supplied "
        "facts from proposed conditions. Return status PROPOSE with all return_fields, or NO_OPENING with "
        "only decline_fields if the ordinary account exhausts the admissible question. Record exposure. "
        "Do not look up cases, search the web or open other files.")
SYNTHESIS = "puzzle deep_question baseline changed_assumption force_a force_b boundary"
POLICY = "RK-QD/2"


def normalized(value):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", value).casefold())


def distinct(row, *keys):
    data = [normalized(row[k]) for k in keys]
    dr.require(all(data) and len(set(data)) == len(keys), "Different reasoning required for " + ", ".join(keys))


def validate_idea(answer):
    if answer.get("status") == "NO_OPENING":
        dr.fields(answer, DECLINE)
        distinct(answer, "ordinary_account", "closed_margin", "missing_contrast")
        return
    dr.require(answer.get("status") == "PROPOSE", "Use PROPOSE or reasoned NO_OPENING")
    dr.fields(answer, IDEA)
    distinct(answer, "puzzle", "deep_question")
    distinct(answer, "force_a", "force_b")
    distinct(answer, "prediction_a", "prediction_b")
    distinct(answer, "baseline", "changed_assumption")
    distinct(answer, "boundary", "falsifier")


def examples():
    """Coordinator-only exact-copy check. No example enters an assignment."""
    data = dr.read(Path(__file__).resolve().parents[1] / "references" / "question-bank.json")
    return {normalized(row[k]) for row in data["standards"] + data["works"]
            for k in ("puzzle", "deep_question")}


def generate(root, binding, used):
    dr.require(binding["policy"] == POLICY, "Use the original release for an old run")
    frame = dr.read(root / "frame.json")
    dr.register(frame, used)
    dr.fields(frame, FRAME)
    dr.require(set(frame) == set(FRAME.split()) | {"run", "session_ref", "isolated"}, "Unexpected frame field")
    workspace = root / "studio"
    workspace.mkdir(mode=0o700)
    jobs = [({"method": k, "role": role},
             {"observation": frame["observation"], "setting": frame["decision_context"],
              "task": prompt + " " + TASK, "decline_fields": DECLINE.split()}, IDEA)
            for k, (role, _, prompt) in METHODS.items()]
    return dr.dispatch(workspace, jobs, {"binding": binding, "frame": frame})


def studio(root, binding, used, *, sealing=False):
    workspace = root / "studio"
    manifest = dr.locked(workspace, "manifest")
    frame = dr.read(root / "frame.json")
    dr.require(manifest["private"] == {"binding": binding, "frame": frame}, "Source or frame changed")
    dr.register(frame, used)
    sealed = dr.inspect(workspace, used) if sealing else dr.verify(workspace, used)
    proposals = {}
    for token, info in manifest["index"].items():
        job = info["job"]
        method = job["method"]
        dr.require(method in METHODS and job["role"] == METHODS[method][0] and method not in proposals,
                   "Unassigned or duplicate method")
        reply = sealed["responses"][token]["reply"]
        validate_idea(reply["answer"])
        proposals[method] = reply
    dr.require(set(proposals) == set(METHODS), "All eight economic methods are required")
    if sealing:
        dr.freeze(workspace, "sealed", sealed)
    return frame, dict(sorted(proposals.items())), dr.stamp(sealed)


def pool(root, binding, used, session, candidate_fields):
    frame, proposals, key = studio(root, binding, used, sealing=True)
    # The synthesizer sees all original questions only after the entire batch is locked.
    dr.save(root / "ideas.json", {k: {"answer": row["answer"], "recognized": row["recognized"]}
                                  for k, row in proposals.items()})
    dr.save(root / "screen.json", {
        **session, "ideas_sha256": key,
        **{k: frame[k] for k in ("location", "author_finding", "overlooked", "anomaly")},
        "dispositions": {k: {"action": "", "reason": ""} for k in METHODS},
        "discarded": "", "next_step": "", "candidate_questions": [], "no_candidate_reason": ""})
    dr.save(root / "candidate-template.json", {**dict.fromkeys((candidate_fields + " " + SYNTHESIS).split(), ""),
                                              "methods": []})
    return key


def verify(root, binding, screen, used):
    frame, proposals, key = studio(root, binding, used)
    dr.require(screen["ideas_sha256"] == key, "Wrong studio round")
    dr.require(dr.read(root / "ideas.json") == {k: {"answer": r["answer"], "recognized": r["recognized"]}
                                                for k, r in proposals.items()}, "Ideas edited after the pool was sealed")
    for name in ("location", "author_finding", "overlooked", "anomaly"):
        dr.require(screen[name] == frame[name], "Keep the independent source reading intact")
    decisions = screen["dispositions"]
    dr.require(isinstance(decisions, dict) and set(decisions) == set(METHODS), "Explain each method's disposition")
    retained, questions, known = set(), set(), examples()
    for candidate in screen["candidate_questions"]:
        dr.fields(candidate, SYNTHESIS)
        distinct(candidate, "puzzle", "deep_question")
        distinct(candidate, "baseline", "changed_assumption")
        distinct(candidate, "force_a", "force_b")
        for field in ("question", "stripped_question", "puzzle", "deep_question"):
            dr.require(normalized(candidate[field]) not in known, "Published teaching question cannot be promoted")
        question = normalized(candidate["deep_question"])
        dr.require(question not in questions, "Consolidate repeated mechanisms")
        questions.add(question)
        methods = candidate["methods"]
        dr.require(isinstance(methods, list) and methods and len(methods) == len(set(methods))
                   and set(methods) <= set(METHODS), "Link the contributing methods")
        retained.update(methods)
    for k, reply in proposals.items():
        row = decisions[k]
        dr.fields(row, "action reason")
        raw = reply["answer"]
        if raw["status"] == "NO_OPENING":
            dr.require(k not in retained and row["action"] == "CLOSED", "No opening cannot support a proposal")
        elif k in retained:
            dr.require(row["action"] == "USE" and not reply["recognized"]
                       and all(normalized(raw[f]) not in known for f in ("puzzle", "deep_question")),
                       "Use fresh, traceable ideas only")
        else:
            dr.require(row["action"] == "ARCHIVE", "Preserve unused proposals and explain why")
    return proposals


def report(root, screen):
    proposals = dr.read(root / "ideas.json")
    lines = ["## 思想發現記錄 · Eight independent approaches",
             "These are the initial questions before testing. The reason beside each records the synthesis decision."]
    for k, (_, label, _) in METHODS.items():
        idea = proposals[k]["answer"]
        row = screen["dispositions"][k]
        lines.append(f"### {k} · {label} · {row['action']}")
        if idea["status"] == "NO_OPENING":
            lines += [idea["ordinary_account"], idea["closed_margin"], idea["missing_contrast"]]
        else:
            lines += [idea["puzzle"], "**" + idea["deep_question"] + "**",
                      idea["force_a"] + " / " + idea["force_b"],
                      idea["common_contrast"], idea["prediction_a"] + " / " + idea["prediction_b"]]
        if proposals[k]["recognized"]:
            lines.append("Prior recognition declared. Excluded from promotion.")
        lines.append(row["reason"])
    return lines
