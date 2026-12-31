"""Invented records show a complete score_review for each institute and what the program refuses."""

import hashlib
import unittest
from copy import deepcopy
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import benchmark
import institute_scores as scores
from institute_review import evidence_label

TEXT = ("A clinic began to send reminders and more appointments were missed. Patients who trusted the reminder "
        "had stopped writing the date down. Patients whose messages always arrived missed no more than before.")
QUOTE = "Patients who trusted the reminder had stopped writing the date down."
OWN_CHECK = {
    "academic": {"redone": [{"what": "Share of missed visits after the reminders", "source": "Table 2, both columns",
                             "result": "42 of 300 visits are 14 percent, as printed", "agrees": True,
                             "central": True}]},
    "taste": {"by": "FRESH_READER", "answer": "Fewer appointments are missed.",
              "reason": "A reminder helps people remember.", "sure": True, "matches": False},
    "output": {"where": "Two bibliographic databases, searched for reminders and missed visits",
               "closest": "Earlier trials report fewer missed visits.",
               "difference": "This work shows when reminders raise the number.", "same": False},
}


def influence(place=62, offered=2, needed=1, quote=QUOTE):
    """Return an estimate in which the lowest steps are offered and needed."""
    return {
        "meaning": "Services that send reminders will also ask for a confirmation.",
        "group": "Articles on health services of the same year", "place": place,
        "lifts": "Every service that sends reminders can check the condition.",
        "steps": [{"offered": {"met": step < offered, "quote": quote if step < offered else "",
                               "location": "Paragraph 1", "reason": "Invented decision for the sample."},
                   "needed": {"met": step < needed, "who": "Health services that send reminders" if step < needed else "",
                              "source": "Paragraph 1", "reason": "Invented decision for the sample."}}
                  for step in range(5)],
        "ten_years": min(offered, needed), "sign": "One service reports failed messages separately.", "year": 2031,
        "obstacle": "Most services do not record failed messages.",
    }


def sample(institute, score=80, quote=QUOTE, science=None, policy=scores.POLICY):
    """Return a record whose answers lead to the given score, with the common statements proved first.

    From 48 upwards a record of the Taste institute proves the whole row on the system. Below that the work proves no
    system, and the current policy divides its sum by two."""
    names = scores.RULES[policy][1][institute]
    total = min(100, score * (4 if science == "FAIL" and institute != "taste" else 1)) // 2 * 2
    halved = "system" in names and policy in scores.STRICT and total < 48
    circle = "system" in names and not halved and total > scores.LIMITS["PHENOMENON"] - 2 * (policy in scores.STRICT)
    total *= 2 if halved else 1
    names = sorted(names, key=lambda name: (name != "system") != halved)
    proved = next(rows[::-1] for rows in product(range(6), repeat=4)
                  if sum(points * number for points, number in zip((8, 6, 4, 2), rows)) == total
                  and (min(rows[:3]) > 0 or not circle))
    record = {
        "answer": "Reminders can raise the number of missed visits because they replace a habit.",
        "own_check": deepcopy(OWN_CHECK[institute]),
        "beside": [
            {"kind": "closest", "work": "An earlier trial of reminders", "distance": "It finds fewer missed visits."},
            {"kind": "ruler", "id": "schelling-1971", "work": "Schelling, neighbourhoods, 1971",
             "distance": "Both show an outcome that nobody wanted. Schelling's reaches far more fields."},
            {"kind": "ruler", "id": "card-krueger-1994", "work": "Card and Krueger, minimum wages, 1994",
             "distance": "Both contradict a firm prediction. The earlier work rules out more rival explanations."},
        ],
        "tests": {name: [{"met": place < number, "quote": quote if place < number else "", "location": "Paragraph 1",
                          "reason": "Invented decision for the sample."} for number in proved]
                  for place, name in enumerate(names)},
        "influence": influence(quote=quote),
    }
    if "system" in names:
        ends = record["tests"]["system"][3]["met"]
        record["system_check"] = {"object": "Reminders of a clinic", "ends_at": quote, "location": "Paragraph 1",
                                  "without_object": "A helper that people trust replaces a habit." if ends else ""}
        if policy in scores.STRICT:
            record["system_check"].update(
                phenomena=["Missed visits after the reminders", "Medicine taken at the wrong time"],
                whole="All patients and clinics of a region",
                alone={place: {"quote": quote, "location": "Paragraph 1", "falls": ends,
                               "reason": "Invented decision for the sample."} for place in scores.PLACES})
    if score >= 70:
        record["challenge"] = {"by": "Second reader", "attack": "Busier patients could explain the missed visits.",
                               "answer": "Patients whose messages always arrived missed no more than before.",
                               "location": "Paragraph 1", "survived": True}
    if score >= 85:
        record["standing"] = {"work": "Schelling, neighbourhoods, 1971", "reason": "The idea is as short and as new.",
                              "confirmed_by": "Third reader"}
    return record


class InstituteScoreTests(unittest.TestCase):
    def check(self, institute, record, score, *, text=TEXT, science=None, policy=scores.POLICY):
        return scores.check(institute, record, score, evidence_label, scores.plain(text), science, policy)

    def refuse(self, message, institute, record, score, **options):
        with self.assertRaisesRegex(ValueError, message):
            self.check(institute, record, score, **options)

    def test_every_score_from_0_to_100_can_be_earned(self):
        for institute in scores.TESTS:
            for score in range(101):
                with self.subTest(institute=institute, score=score):
                    record = sample(institute, score)
                    self.assertLessEqual(abs(self.check(institute, record, score)["count"] - score), 1)

    def test_a_score_follows_from_the_answers(self):
        for institute in scores.TESTS:
            record = sample(institute, 46)
            self.assertEqual(self.check(institute, record, 45)["count"], 46)
            for score in (0, 44, 48, 60, 100):
                self.refuse("add up to 46", institute, record, score)
            start = 10 if institute == "taste" else 20
            for place, points in enumerate((2, 4, 6, 8)):
                changed = sample(institute, start)
                answer = next(row[place] for row in changed["tests"].values() if not row[place]["met"])
                answer.update(met=True, quote=QUOTE)
                self.assertEqual(scores.count(institute, changed), start + points // (2 if institute == "taste" else 1))

    def test_a_work_that_proves_no_system_is_filtered_out(self):
        rows = {"PHENOMENON": (True, True, True, False), "HALF": (True, False, True, True),
                "SYSTEM": (False, True, True, True)}
        counts = {scores.POLICY: {"PHENOMENON": (46, 6), "HALF": (68, 16), "SYSTEM": (98, 18)},
                  scores.ENDING: {"PHENOMENON": (48, 12), "HALF": (68, 16), "SYSTEM": (98, 18)}}
        for policy, verdict, others in product(counts, rows, (True, False)):
            with self.subTest(policy=policy, verdict=verdict, others=others):
                record = sample("taste", 100, policy=policy)
                for name, answers in record["tests"].items():
                    for place, answer in enumerate(answers):
                        answer["met"] = rows[verdict][place] if name == "system" else others
                total = counts[policy][verdict][0 if others else 1]
                self.assertEqual(scores.count("taste", record, policy=policy), total)
                found = self.check("taste", record, total, policy=policy)
                self.assertEqual((found["policy"], found["system"]["verdict"]), (policy, verdict))
                self.assertEqual(found["system"]["ends_at"], QUOTE)
                self.assertEqual("whole" in found["system"], policy in scores.STRICT)
                if others and verdict != "SYSTEM":
                    self.refuse(f"add up to {total}", "taste", record, 90, policy=policy)
        self.assertNotIn("system", self.check("academic", sample("academic", 40), 40))

    def test_touching_a_system_proves_nothing(self):
        """The analysis shows both directions and the last sentence is wise. The question and the advice do without them."""
        record = sample("taste", 100)
        for place in ("question", "conclusion"):
            record["system_check"]["alone"][place]["falls"] = False
        self.refuse("still stands when the object stands alone: question, conclusion", "taste", record, 100)
        record["tests"]["system"][3].update(met=False, quote="")
        found = self.check("taste", record, 46)
        self.assertEqual(found["system"]["verdict"], "PHENOMENON")
        self.assertEqual(found["system"]["stands"], ["question", "conclusion"])
        self.assertTrue(found["system"]["without_object"])

    def test_the_end_of_the_work_has_to_be_shown(self):
        record = sample("taste", 100)
        for change, message in ((("ends_at", "Every helper makes people careless."), "widest claim in system_check"),
                                (("without_object", " "), "system 4 is a no when nothing is left"),
                                (("without_object", None), "or stays empty"), (("object", ""), "system_check.object")):
            wrong = deepcopy(record)
            wrong["system_check"].update([change])
            self.refuse(message, "taste", wrong, 100)
        def alone(**change):
            return "alone", {**record["system_check"]["alone"], "question": {
                **record["system_check"]["alone"]["question"], **change}}
        for change, message in ((("phenomena", ["Missed visits", "Missed visits"]), "system 1 needs two phenomena"),
                                (("phenomena", "Missed visits"), "lists what the work traces"),
                                (("whole", " "), "without a whole on which many"), (("whole", None), "or stays empty"),
                                (("alone", {}), "decides these places: question, result, explanation, conclusion"),
                                (alone(quote=""), "alone question.quote"), (alone(falls="yes"), "true or false"),
                                (alone(quote="Every helper makes people careless."), "alone question is not in the locked")):
            wrong = deepcopy(record)
            wrong["system_check"].update([change])
            with self.subTest(change=change):
                self.refuse(message, "taste", wrong, 100)
        empty = sample("taste", 30)
        empty["system_check"].update(phenomena=[], whole="", alone={place: {"falls": False, "reason": "It says nothing."}
                                                                   for place in scores.PLACES})
        for answer in empty["tests"]["system"]:
            answer.update(met=False, quote="")
        total = scores.count("taste", empty)
        self.assertEqual(self.check("taste", empty, total)["system"]["stands"], list(scores.PLACES))
        del wrong["system_check"]
        self.refuse("supply system_check", "taste", wrong, 100)
        for place in (1, 2):
            record["tests"]["system"][place].update(met=False, quote="")
        self.refuse("system 4 needs a mechanism", "taste", record, 68)

    def test_great_works_come_from_the_benchmark(self):
        def check(works, record):
            return scores.check("output", record, 45, evidence_label, scores.plain(TEXT), works=works)

        general = benchmark.works(benchmark.describe(benchmark.locate("general")))
        check(general, sample("output", 45))
        with self.assertRaisesRegex(ValueError, "from the benchmark of the field"):
            check({"field": {"lake-1"}, "all": general["all"] | {"lake-1"}}, sample("output", 45))
        record = sample("output", 45)
        record["beside"][1]["id"] = "my-own-favourite"
        with self.assertRaisesRegex(ValueError, "the id under which"):
            check(general, record)

    def test_a_review_under_an_earlier_policy_can_be_replayed(self):
        wording = {scores.EARLIER: ("097e5dd9f2318f45", "78060a057bb17b1b", "da3a101a7be2de21"),
                   scores.PROVEN: ("0140426cff777f76", "00990297661434d1", "26f096107af5b629"),
                   scores.ENDING: ("4f6b71c9866bb759", "1d46b7f224ae932e", "8f973813342710fd")}
        for policy, starts in wording.items():
            for institute, start in zip(scores.QUESTIONS, starts):
                text = scores.instruction(institute, policy)
                self.assertEqual(hashlib.sha256(text.encode()).hexdigest()[:16], start)
        for institute in scores.QUESTIONS:
            self.assertIn("only touches a system is filtered out", scores.instruction(institute))
        self.assertIn("Let the object stand alone", scores.instruction("taste"))
        for joint, gate in (({"score_policy": scores.POLICY}, True), ({"score_policy": scores.ENDING}, True),
                            ({"score_policy": scores.EARLIER}, False), ({}, False)):
            self.assertEqual(scores.has_gate(joint), gate)
        record = sample("taste", 90, policy=scores.EARLIER)
        found = scores.check("taste", record, 90, evidence_label, scores.plain(TEXT), policy=scores.EARLIER)
        self.assertEqual((found["policy"], found["count"], "system" in found), (scores.EARLIER, 90, False))
        self.assertIn("economy", found["tests"])
        self.refuse("decide exactly these tests", "taste", record, 90)

    def test_errors_cannot_be_balanced(self):
        for institute in ("academic", "output"):
            self.refuse("add up to 25", institute, sample(institute, 100), 100, science="FAIL")
            self.refuse("add up to 68", institute, sample(institute, 100), 100, science="HOLD")
            self.assertEqual(self.check(institute, sample(institute, 60), 60, science="HOLD")["count"], 60)
        self.assertEqual(self.check("taste", sample("taste", 80), 80, science="FAIL")["count"], 80)
        wrong = sample("academic", 80)
        wrong["own_check"]["redone"][0]["agrees"] = False
        self.refuse("central only when", "academic", wrong, 40)
        wrong["own_check"]["redone"][0]["corrected"] = "Reminders left the number of missed visits unchanged."
        self.refuse("holds when redone", "academic", wrong, 40)
        wrong["tests"]["recalculation"][1].update(met=False, quote="")
        self.refuse("add up to 38", "academic", wrong, 76)
        self.check("academic", wrong, 38)
        wrong["own_check"]["redone"][0]["central"] = False
        self.assertEqual(self.check("academic", wrong, 76)["count"], 76)

    def test_own_work_binds_the_answer(self):
        record = sample("taste", 100)
        record["own_check"]["matches"] = True
        self.refuse("idea 3 is a no", "taste", record, 100)
        record["own_check"]["sure"] = False
        self.check("taste", record, 100)
        record = sample("output", 100)
        record["own_check"]["same"] = True
        self.refuse("increment 3 and every answer on support", "output", record, 100)
        for name in ("support", "reach", "use"):
            record["tests"][name] = [dict(answer, met=False, quote="") for answer in record["tests"][name]]
        self.refuse("increment 3", "output", record, 40)
        record["tests"]["increment"][2].update(met=False, quote="")
        self.check("output", record, 34)

    def test_quotations_must_stand_in_the_manuscript(self):
        for quote in ("Patients trusted the message.", "the", "Patients who trusted … forgot everything"):
            with self.subTest(quote=quote):
                self.refuse("not in the locked manuscript", "output", sample("output", 75, quote), 75)
        for quote in ("Patients who  trusted\nthe re-\nminder", "A clinic began … more appointments were missed."):
            with self.subTest(quote=quote):
                self.check("output", sample("output", 75, quote), 75)

    def test_a_high_score_needs_the_second_reader_and_a_named_equal(self):
        record = sample("academic", 70)
        record["challenge"]["survived"] = False
        self.refuse("survive the second reader", "academic", record, 70)
        del record["challenge"]
        self.refuse("supply challenge", "academic", record, 70)
        self.check("academic", record, 69)
        record = sample("taste", 86)
        del record["standing"]
        self.refuse("supply standing", "taste", record, 86)
        self.check("taste", sample("taste", 84), 84)

    def test_missing_parts_are_refused(self):
        for institute in scores.TESTS:
            for change in ("answer", "own_check", "beside", "tests", "influence"):
                with self.subTest(institute=institute, change=change):
                    record = sample(institute, 55)
                    del record[change]
                    with self.assertRaises(ValueError):
                        self.check(institute, record, 55)
        record = sample("taste", 55)
        record["tests"]["idea"].pop()
        self.refuse("four answers", "taste", record, 55)
        record = sample("taste", 55)
        record["beside"].pop()
        self.refuse("two works of the ruler", "taste", record, 55)
        record = sample("academic", 55)
        record["own_check"]["redone"] = []
        self.refuse("redo at least one", "academic", record, 55)

    def test_influence_stands_beside_the_score(self):
        for place in (0, 7, 50, 100):
            for institute in scores.TESTS:
                with self.subTest(institute=institute, place=place):
                    record = sample(institute, 45)
                    record["influence"] = influence(place)
                    found = self.check(institute, record, 45)
                    self.assertEqual((found["count"], found["influence"]["number"]), (44, place))
        record = sample("academic", 20, science="FAIL")
        self.assertEqual(self.check("academic", record, 20, science="FAIL")["influence"]["number"], 0)
        for place in (-1, 101, 50.5, None, True):
            record["influence"] = influence(place)
            self.refuse("place among 100", "academic", record, 20, science="FAIL")
        for offered, needed, highest in ((0, 5, 0), (1, 0, 0), (3, 2, 2), (5, 5, 5)):
            record = sample("output", 45)
            record["influence"] = influence(50, offered, needed)
            self.assertEqual(self.check("output", record, 45)["influence"]["ten_years"], highest)
            record["influence"]["ten_years"] = highest + 1
            self.refuse(f"between 0 and {highest}", "output", record, 45)
        for change, message in (("meaning", "influence.meaning"), ("sign", "influence.sign"), ("ten_years", "expected after ten years"),
                                ("lifts", "influence.lifts"), ("group", "influence.group"), ("year", "year"), ("steps", "five steps")):
            record = sample("taste", 45)
            del record["influence"][change]
            self.refuse(message, "taste", record, 45)
        record = sample("taste", 45)
        record["influence"]["steps"][0]["offered"]["quote"] = "Everybody will use this."
        self.refuse("influence 1 is not in the locked manuscript", "taste", record, 45)
        record = sample("taste", 45)
        record["influence"]["steps"][0]["needed"]["who"] = ""
        self.refuse("influence 1 needed.who", "taste", record, 45)

    def test_two_readers_are_compared_by_statement(self):
        first = {"score": 46, "score_review": sample("taste", 46)}
        second = deepcopy(first)
        self.assertEqual(scores.compare([first, second])["same"], 30)
        answer = second["score_review"]["tests"]["idea"][3]
        answer["met"] = not answer["met"]
        second["score_review"]["influence"]["steps"][4]["needed"]["met"] = True
        second["score_review"]["influence"]["place"] = 48
        found = scores.compare([first, second])
        self.assertEqual(found["expected_places"], [62, 48])
        self.assertEqual((found["readers"], found["statements"], found["same"]), (2, 30, 28))
        self.assertEqual(found["different"], ["idea 4", "influence 5 needed"])
        sealed = {"judgment": {"score_review": self.check("taste", first["score_review"], 46)}}
        self.assertEqual(scores.compare([first, sealed])["different"], [])
        for wrong in ([first], [first, {"score_review": sample("output", 46)}]):
            with self.assertRaisesRegex(ValueError, "at least two readers of the same institute"):
                scores.compare(wrong)

    def test_a_second_reading_is_recorded(self):
        record = sample("output", 45)
        self.assertIsNone(self.check("output", record, 45)["second_reading"])
        record["second_reading"] = {"by": "Second reader, another model", "same": 28, "place": 49,
                                    "settled": "Both answers became a no after a look at the passage."}
        found = self.check("output", record, 45)
        self.assertEqual((found["second_reading"]["same"], found["influence"]["number"]), (28, 56))
        for change, message in ((("same", 31), "thirty statements"), (("place", 101), "expected alone")):
            wrong = deepcopy(record)
            wrong["second_reading"].update([change])
            self.refuse(message, "output", wrong, 45)

    def test_the_spread_of_several_works(self):
        seals = []
        for score in (6, 14, 40, 92):
            record = sample("taste", score)
            seals.append({"institute": "taste", "judgment": {
                "value": score, "score_review": self.check("taste", record, score)}})
        seals.append({"institute": "output", "judgment": {"value": 85}})
        found = scores.spread(seals)
        self.assertEqual(list(found), ["taste"])
        self.assertEqual([found["taste"][key] for key in ("works", "lowest", "highest", "in_fullest_ten_points")],
                         [4, 6, 92, 2])
        self.assertEqual(found["taste"]["influence"], [62, 62, 62, 62])
        self.assertEqual(found["taste"]["verdicts"], {"SYSTEM": 1, "HALF": 0, "PHENOMENON": 3})
        self.assertIn("question 1", found["taste"]["met_by_all"])
        self.assertIn("consequence 4", found["taste"]["met_by_none"])

    def test_earlier_plans_and_capacity_rows(self):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "paper.md"
            source.write_text(TEXT, encoding="utf-8")
            result = {"value": 90, "scientific_check": None}
            scores.attach({}, "taste", {}, result, evidence_label, source)
            self.assertNotIn("score_review", result)
            joint = {"score_policy": scores.POLICY}
            for institute, row in (("taste", "CR01"), ("output", "CR02")):
                record = {"score_review": sample(institute, 45), "crs_rows": [{"id": row, "score": 60}]}
                with self.assertRaisesRegex(ValueError, "may not exceed 45"):
                    scores.attach(joint, institute, record, {"value": 45}, evidence_label, source)
            record = {"score_review": sample("output", 45), "crs_rows": [{"id": "CR05", "score": 31}]}
            with self.assertRaisesRegex(ValueError, "CR05 may not exceed 30"):
                scores.attach(joint, "output", record, {"value": 45}, evidence_label, source)
            record["crs_rows"][0]["score"] = 30
            result = {"value": 45}
            scores.attach(joint, "output", record, result, evidence_label, source)
            self.assertEqual(result["score_review"]["quotations"], "FOUND_IN_MANUSCRIPT")
            with self.assertRaisesRegex(ValueError, "Unknown score policy"):
                scores.attach({"score_policy": "other/1"}, "output", record, result, evidence_label, source)


if __name__ == "__main__":
    unittest.main()
