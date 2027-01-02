import copy
import unittest

import question_weave as qw

Q = "Why do the towns with the most fire stations lose the most houses?"
TEXT = ("Towns with many stations lost 40 houses a year and the others 12. " + Q + " The stations might be badly run. "
        "Among towns with equally old houses those with more stations lose fewer. This holds where the houses are of one age.")
RECORD = {"protocol": "RK-QW/1", "questions": [{
    "id": "Q1", "question": Q,
    "premise": {"status": "OBSERVED", "quote": "Towns with many stations lost 40 houses a year and the others 12."},
    "answer": {"status": "ANSWERED", "quote": "those with more stations lose fewer"}}]}


class Weave(unittest.TestCase):
    def setUp(self):
        self.record = copy.deepcopy(RECORD)
        self.item = self.record["questions"][0]

    def stops(self, word, text=TEXT, abstract=None):
        problems, _ = qw.check(self.record, text, abstract)
        self.assertTrue(any(word in p for p in problems), problems)

    def test_supported_and_answered(self):
        self.assertEqual(qw.check(self.record, TEXT), ([], []))

    def test_line_breaks_and_quotation_marks_do_not_matter(self):
        self.assertEqual(qw.check(self.record, TEXT.replace(" ", "\n", 9))[0], [])

    def test_unknown_premise_stops(self):
        self.item["premise"]["status"] = "UNKNOWN"
        self.stops("premise is true")

    def test_question_is_no_proof_of_itself(self):
        self.item["premise"]["quote"] = Q
        self.stops("own premise")

    def test_open_answer_stops(self):
        self.item["answer"]["status"] = "OPEN"
        self.stops("next study")

    def test_answer_before_the_question_stops(self):
        self.item["answer"]["quote"] = "Towns with many stations lost 40 houses"
        self.stops("does not follow")

    def test_distant_answer_stops(self):
        self.stops("does not follow", TEXT.replace("The stations might", "Filler text. " * 600 + "The stations might"))

    def test_conditional_answer_needs_its_condition(self):
        self.item["answer"]["status"] = "CONDITIONAL"
        self.stops("condition is missing")
        self.item["answer"]["condition"] = "where the houses are of one age"
        self.assertEqual(qw.check(self.record, TEXT)[0], [])

    def test_abstract(self):
        self.assertEqual(qw.check(self.record, TEXT, Q + " Compared with equals, those with more stations lose fewer houses.")[0], [])
        self.stops("without answering", abstract=Q + " We study this.")
        self.stops("ends on a question", abstract="We study fires. " + Q)
        self.stops("without answering", abstract="What is a town? We study fires.")

    def test_other_questions_are_listed(self):
        self.assertEqual(qw.check(self.record, TEXT + " Who pays for them?")[1], ["Who pays for them?"])

    def test_broken_records(self):
        for broken in ({}, [], {"protocol": "RK-QW/1", "questions": []}, {"protocol": "RK-QW/1", "questions": [3]},
                       {"protocol": "RK-QW/1", "questions": [{"id": "Q1", "question": Q, "premise": 1, "answer": None}]}):
            self.assertTrue(qw.check(broken, TEXT)[0])


if __name__ == "__main__":
    unittest.main()
