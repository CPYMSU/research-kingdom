"""Count a score from decided statements and check the expected influence. Readers judge the reasons."""

import json
import re
import sys
import unicodedata
from pathlib import Path

import benchmark
from chair_quotes import manuscript_paragraphs

POLICY = "earned-score/4"
PROVEN = "earned-score/3"
ENDING = "earned-score/2"
EARLIER = "earned-score/1"
STRICT = (POLICY, PROVEN)
QUESTIONS = {
    "academic": "How sure can a careful reader be that the central claim is true?",
    "taste": "Does an informed reader understand better how the world runs, and did the author bring that about?",
    "output": "What does the field know, or what can people do, that was not possible before?",
}
TESTS = {
    "academic": ("claim", "measure", "contrast", "recalculation", "endurance"),
    "taste": ("question", "idea", "explanation", "system", "consequence"),
    "output": ("increment", "support", "reach", "use", "handover"),
}
FUTURE = {
    "academic": "Will others stand on it?",
    "taste": "Will people think differently because of it?",
    "output": "Will people use it?",
}
OWN_WORK = {
    "academic": "Redo at least one decisive number, step or quotation yourself.",
    "taste": "Record the answer that a reader would have expected before the findings were shown.",
    "output": "Look for the closest earlier result yourself and record where you searched.",
}


# A review that was planned under an earlier policy keeps its question, its rows and its sums.
RULES = {
    POLICY: (QUESTIONS, TESTS),
    PROVEN: (QUESTIONS, TESTS),
    ENDING: (QUESTIONS, TESTS),
    EARLIER: (
        {**QUESTIONS, "taste": "Does an informed reader see the subject differently after reading, and did the author "
                               "bring that about?"},
        {**TESTS, "taste": ("question", "idea", "explanation", "economy", "consequence")},
    ),
}
VERDICTS = {
    POLICY: {
        "SYSTEM": "The analysis proves what the parts do to the whole and how it acts back, and every step of the argument "
                  "rests on this proof.",
        "HALF": "The whole argument rests on the system, and the analysis proves one direction only.",
        "PHENOMENON": "The work does not prove a system, even if it touches one. It is filtered out and receives no formal "
                      "grade.",
    },
    ENDING: {
        "SYSTEM": "The work shows how the parts make the whole and how the whole acts back, and it ends at the system.",
        "HALF": "The work ends at the system and shows one direction only.",
        "PHENOMENON": "The work stops at its phenomenon. It is filtered out and receives no formal grade.",
    },
}
VERDICTS[PROVEN] = VERDICTS[POLICY]
LIMITS = {"SYSTEM": 100, "HALF": 68, "PHENOMENON": 48}
# These places of the argument have to fall when the object stands alone.
PLACES = ("question", "result", "explanation", "conclusion")


def instruction(institute, policy=POLICY):
    questions, tests = RULES[policy]
    standard, field, end = "", "", ""
    if policy != EARLIER:
        field = (" The benchmark in this handoff names the great works and the proof of the field. If it belongs to "
                 "another field, say so and return NE.")
    if policy == ENDING:
        standard = (" Apply references/system-thinking.md. A work that ends at its own small phenomenon and a remedy is "
                    "filtered out, however carefully it was done.")
        end = " Copy the widest claim of the work, take the object out of it and record system_check."
    elif policy in STRICT:
        standard = (" Apply references/system-thinking.md. The analysis and every step of the argument have to prove a system "
                    "on which many people depend or in which they live. A single device, team, firm or programme is none. "
                    "A work that only touches a system is filtered out, however carefully it was done.")
        end = (" Let the object stand alone, then take it out of the widest claim, and record both tests in system_check.")
        if policy == POLICY:
            end = (" Say with references/system-dynamics.md which force moves the whole and when it no longer returns."
                   + end + " What the author did not study earns nothing, even when you can easily imagine it.")
    end = end if institute == "taste" else ""
    return (
        f"{standard} Count the number with references/institute-scores.md and references/ruler.md.{field} "
        f"Answer only this question: {questions[institute]} {OWN_WORK[institute]}{end} "
        "Decide the four statements in each of the rows "
        f"{', '.join(tests[institute])} with yes or no and prove every yes with a quoted passage. "
        "Use the whole range from 0 to 100. Say what the work means for the future and the world, and estimate with "
        f"references/expected-influence.md where it will stand among 100 comparable works: {FUTURE[institute]} "
        "Include score_review in the judgment."
    )


def has_gate(joint):
    """Plans since earned-score/2 filter by the system and need the benchmark of the field."""
    return joint.get("score_policy") in (*STRICT, ENDING)


def plain(text):
    """Compare wording only. Layout, dashes and the style of quotation marks do not count."""
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(str.maketrans({"“": '"', "”": '"', "„": '"', "’": "'", "‘": "'"}))
    return "".join(sign for sign in text if not sign.isspace() and unicodedata.category(sign) not in ("Pd", "Cf"))


def quoted(quote, manuscript):
    """Every part of the quotation must stand in the manuscript. An ellipsis marks an omission."""
    parts = [plain(part) for part in re.split(r"\[?(?:\.\.\.|…)\]?", quote)]
    parts = [part for part in parts if part]
    return bool(parts) and sum(map(len, parts)) >= 8 and all(part in manuscript for part in parts)


def points(answers):
    """The four statements of a row run from common to rare and earn 2, 4, 6 and 8 points."""
    return sum(2 * place for place, met in enumerate(answers, 1) if met)


def verdict(met):
    """Read the four answers on the system. The last one says whether the whole argument rests on it."""
    _, whole, back, meaning = met
    return "PHENOMENON" if not meaning else "SYSTEM" if whole and back else "HALF"


def count(institute, row, science=None, policy=POLICY):
    """Add up the points of the five rows and apply the rules for errors and for works that prove no system."""
    total = sum(points(answer["met"] for answer in answers) for answers in row["tests"].values())
    if "system" in row["tests"]:
        found = verdict(answer["met"] for answer in row["tests"]["system"])
        total = total // 2 if policy in STRICT and found == "PHENOMENON" else min(total, LIMITS[found])
    if institute == "academic" and any(item["central"] and not item["agrees"] for item in row["own_check"]["redone"]):
        total //= 2
    if institute != "taste":
        total = total // 4 if science == "FAIL" else min(total, 68) if science == "HOLD" else total
    return total


def expected_place(future, second=None, science=None):
    """Average the places that the lead and the second reader expect. The spread of an error counts for nothing."""
    if science == "FAIL":
        return 0
    places = [future["place"]] + ([second["place"]] if second else [])
    return (2 * sum(places) + len(places)) // (2 * len(places))


def check(institute, row, score, label, manuscript=None, science=None, policy=POLICY, works=None):
    """Verify one institute's record and return the summary that is sealed with the score."""
    names = RULES[policy][1][institute]

    def require(ok, message):
        if not ok:
            raise ValueError("score_review: " + message)

    def text(record, name, *fields):
        require(isinstance(record, dict), f"supply {name}")
        for field in fields:
            label(record.get(field), f"score_review.{name}.{field}")

    def flags(record, name, *fields):
        require(all(type(record.get(field)) is bool for field in fields), f"{name} needs true or false for {fields}")

    require(isinstance(row, dict), "supply the record described in references/institute-scores.md")
    label(row.get("answer"), "score_review.answer")

    tests = row.get("tests")
    require(isinstance(tests, dict) and set(tests) == set(names),
            "decide exactly these tests: " + ", ".join(names))
    for name, answers in tests.items():
        require(isinstance(answers, list) and len(answers) == 4, f"{name} needs its four answers in order")
        for number, answer in enumerate(answers, 1):
            place = f"{name} {number}"
            text(answer, place, "location", "reason")
            flags(answer, place, "met")
            if answer["met"]:
                label(answer.get("quote"), f"score_review.{place}.quote")
                require(manuscript is None or quoted(answer["quote"], manuscript),
                        f"the quotation for {place} is not in the locked manuscript. "
                        "Quote word for word and mark omissions")

    own = row.get("own_check")
    require(isinstance(own, dict), "record the piece of work that the institute did itself")
    if institute == "academic":
        redone = own.get("redone")
        require(isinstance(redone, list) and redone, "redo at least one number, step or quotation")
        for item in redone:
            text(item, "redone", "what", "source", "result")
            flags(item, "redone", "agrees", "central")
            if item["central"] and not item["agrees"]:
                require(item.get("corrected"), "an error is central only when `corrected` holds the sentence on the "
                        "main finding as it has to read after the correction")
                label(item["corrected"], "score_review.redone.corrected")
        central = [item["agrees"] for item in redone if item["central"]]
        require(not tests["recalculation"][1]["met"] or central and all(central),
                "recalculation 2 needs a decisive result that holds when redone")
    elif institute == "taste":
        text(own, "own_check", "answer", "reason")
        flags(own, "own_check", "sure", "matches")
        require(own.get("by") in ("FRESH_READER", "LEAD"), "say who wrote the expected answer")
        require(not (own["sure"] and own["matches"] and tests["idea"][2]["met"]),
                "idea 3 is a no when a reader expected the answer with certainty")
        if "system" in tests:
            end = row.get("system_check")
            text(end, "system_check", "object", "ends_at", "location")
            require(isinstance(end.get("without_object"), str),
                    "system_check.without_object holds the widest claim after the object has been taken out, or stays empty")
            require(manuscript is None or quoted(end["ends_at"], manuscript),
                    "the widest claim in system_check is not in the locked manuscript. Quote it word for word")
            named, whole, back, meaning = (answer["met"] for answer in tests["system"])
            if policy in STRICT:
                phenomena, alone = end.get("phenomena"), end.get("alone")
                require(isinstance(phenomena, list), "system_check.phenomena lists what the work traces to one mechanism")
                for item in phenomena:
                    label(item, "score_review.system_check.phenomena")
                require(not named or len(set(phenomena)) >= 2,
                        "system 1 needs two phenomena that take part in one mechanism")
                require(isinstance(end.get("whole"), str),
                        "system_check.whole names the whole that the analysis treats, or stays empty")
                require(end["whole"].strip() or not (whole or back or meaning),
                        "system 2 to 4 are a no without a whole on which many people depend")
                require(isinstance(alone, dict) and set(alone) == set(PLACES),
                        "system_check.alone decides these places: " + ", ".join(PLACES))
                for name, item in alone.items():
                    text(item, f"alone {name}", "reason")
                    flags(item, f"alone {name}", "falls")
                    if item["falls"] or item.get("quote"):
                        text(item, f"alone {name}", "quote", "location")
                        require(manuscript is None or quoted(item["quote"], manuscript),
                                f"the quotation for alone {name} is not in the locked manuscript")
                stands = [name for name in PLACES if not alone[name]["falls"]]
                require(not meaning or not stands, "system 4 is a no while this still stands when the object stands alone: "
                        + ", ".join(stands))
            require(not meaning or end["without_object"].strip(),
                    "system 4 is a no when nothing is left of the widest claim without its object")
            require(not meaning or whole or back,
                    "system 4 needs a mechanism that the work proves, so system 2 or 3 has to be a yes")
    else:
        text(own, "own_check", "where", "closest", "difference")
        flags(own, "own_check", "same")
        rest = [tests["increment"][2], *tests["support"], *tests["reach"], *tests["use"]]
        require(not (own["same"] and any(answer["met"] for answer in rest)),
                "increment 3 and every answer on support, reach and use are a no when an earlier source says the same")

    beside = row.get("beside")
    require(isinstance(beside, list), "put three works beside this one")
    for item in beside:
        text(item, "beside", "work", "distance")
        require(item.get("kind") in ("closest", "ruler"), "name each work beside this one as closest or ruler")
    kinds = [item["kind"] for item in beside]
    require(kinds.count("closest") >= 1 and kinds.count("ruler") >= 2,
            "compare with the closest earlier work and two works of the ruler")
    if works is not None:
        found = [item.get("id") for item in beside if item["kind"] == "ruler"]
        require(set(found) <= works["all"], "give each great work the id under which the benchmark or the ruler lists it")
        require(set(found) & works["field"], "take at least one great work from the benchmark of the field")

    future = row.get("influence")
    text(future, "influence", "meaning", "group", "lifts", "obstacle", "sign")
    require(type(future.get("place")) is int and 0 <= future["place"] <= 100,
            "influence needs the expected place among 100 comparable works, from 0 to 100")
    require(type(future.get("year")) is int, "influence needs the year in which the sign can be looked up")
    steps = future.get("steps")
    require(isinstance(steps, list) and len(steps) == 5 and all(isinstance(step, dict) for step in steps),
            "influence needs its five steps in order")
    for number, step in enumerate(steps, 1):
        for side in ("offered", "needed"):
            text(step.get(side), f"influence {number} {side}", "reason")
            flags(step[side], f"influence {number} {side}", "met")
        if step["offered"]["met"]:
            text(step["offered"], f"influence {number} offered", "quote", "location")
            require(manuscript is None or quoted(step["offered"]["quote"], manuscript),
                    f"the quotation for influence {number} is not in the locked manuscript")
        if step["needed"]["met"]:
            text(step["needed"], f"influence {number} needed", "who", "source")
    highest = max((number for number, step in enumerate(steps, 1)
                   if step["offered"]["met"] and step["needed"]["met"]), default=0)
    require(type(future.get("ten_years")) is int and 0 <= future["ten_years"] <= highest,
            f"the step expected after ten years lies between 0 and {highest}, the highest with both answers yes")

    second = row.get("second_reading")
    if second is not None:
        text(second, "second_reading", "by", "settled")
        require(type(second.get("same")) is int and 0 <= second["same"] <= 30,
                "second_reading needs the number of the thirty statements that both readers answered alike")
        require(type(second.get("place")) is int and 0 <= second["place"] <= 100,
                "second_reading needs the place that this reader expected alone, from 0 to 100")

    total = count(institute, row, science, policy)
    require(abs(score - total) <= 1, f"the answers add up to {total}. Stay within one point of it")
    if score >= 70:
        text(row.get("challenge"), "challenge", "by", "attack", "answer", "location")
        flags(row["challenge"], "challenge", "survived")
        require(row["challenge"]["survived"], "a score of 70 or more has to survive the second reader")
    if score >= 85:
        text(row.get("standing"), "standing", "work", "reason", "confirmed_by")
    return {
        "policy": policy,
        "count": total,
        "tests": {name: [answer["met"] for answer in tests[name]] for name in names},
        **({"system": {"verdict": verdict(answer["met"] for answer in tests["system"]),
                       **{name: row["system_check"][name] for name in ("object", "ends_at", "location", "without_object")},
                       **({"whole": row["system_check"]["whole"], "phenomena": row["system_check"]["phenomena"],
                           "stands": stands} if policy in STRICT else {})}}
           if "system" in tests else {}),
        "quotations": "UNVERIFIED" if manuscript is None else "FOUND_IN_MANUSCRIPT",
        "second_reading": second and {name: second[name] for name in ("by", "same", "settled", "place")},
        "influence": {
            "number": expected_place(future, second, science),
            "steps": [[step["offered"]["met"], step["needed"]["met"]] for step in steps],
            **{name: future[name] for name in ("meaning", "group", "place", "lifts", "obstacle", "ten_years", "sign", "year")},
        },
    }


def spread(seals):
    """Show for each institute how far the scores of different works lie apart and which answers separated nothing."""
    result = {}
    for institute, names in TESTS.items():
        rows = [seal["judgment"] for seal in seals if seal["institute"] == institute]
        rows = [row for row in rows if row.get("score_review", {}).get("policy") == POLICY]
        if not rows:
            continue
        values = sorted(row["value"] for row in rows)
        answers = {f"{name} {place + 1}": [row["score_review"]["tests"][name][place] for row in rows]
                   for name in names for place in range(4)}
        result[institute] = {
            "works": len(values), "lowest": values[0], "highest": values[-1],
            "influence": sorted(row["score_review"]["influence"]["number"] for row in rows),
            "in_fullest_ten_points": max(sum(low <= value <= low + 10 for value in values) for low in values),
            "met_by_all": [name for name, met in answers.items() if all(met)],
            "met_by_none": [name for name, met in answers.items() if not any(met)],
        }
        if "system" in names:
            ends = [row["score_review"]["system"]["verdict"] for row in rows]
            result[institute]["verdicts"] = {name: ends.count(name) for name in LIMITS}
    return result


def answers(record):
    """Name every yes and no of one reader. The judgment may be sealed or not."""
    review = record.get("judgment", record)["score_review"]
    found = {f"{name} {place}": answer for name, row in review["tests"].items() for place, answer in enumerate(row, 1)}
    for place, step in enumerate(review["influence"]["steps"], 1):
        sides = (step["offered"], step["needed"]) if isinstance(step, dict) else step
        found.update({f"influence {place} {side}": answer for side, answer in zip(("offered", "needed"), sides)})
    return {name: answer["met"] if isinstance(answer, dict) else answer for name, answer in found.items()}


def compare(records):
    """Show how far several readers of the same work agree and on which statements they differ."""
    readers = [answers(record) for record in records]
    if len(readers) < 2 or len({frozenset(reader) for reader in readers}) != 1:
        raise ValueError("Compare at least two readers of the same institute")
    different = [name for name in readers[0] if len({reader[name] for reader in readers}) > 1]
    places = [record.get("judgment", record)["score_review"]["influence"]["place"] for record in records]
    return {"readers": len(readers), "statements": len(readers[0]), "same": len(readers[0]) - len(different),
            "different": different, "expected_places": places}


def attach(joint, institute, record, result, label, source):
    """Add the checked record to a current judgment. A plan without the policy keeps its earlier scale."""
    if "score_policy" not in joint:
        return
    policy = joint["score_policy"]
    if policy not in RULES:
        raise ValueError("Unknown score policy")
    if result["value"] is None:
        return
    paragraphs = manuscript_paragraphs(source)
    science = (record.get("scientific_check") or {}).get("status")
    summary = check(institute, record.get("score_review"), result["value"], label,
                    plain("".join(paragraphs)) if paragraphs else None, science, policy,
                    benchmark.works(joint["benchmark"]) if "benchmark" in joint else None)
    limits = {"CR01": summary["count"] + 1, "CR02": summary["count"] + 1,
              "CR05": 5 * points(summary["tests"].get("use", []))}
    for item in record.get("crs_rows") or []:
        value, limit = item.get("score"), limits.get(item.get("id"))
        if limit is not None and type(value) in (int, float) and value > limit:
            raise ValueError(f"score_review: {item['id']} may not exceed {limit}")
    result["score_review"] = summary


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("spread", "compare"):
        raise SystemExit("Use: institute_scores.py spread SEAL...  or  institute_scores.py compare JUDGMENT JUDGMENT...")
    work = spread if sys.argv[1] == "spread" else compare
    print(json.dumps(work([json.loads(Path(name).read_text(encoding="utf-8")) for name in sys.argv[2:]]), indent=2))
