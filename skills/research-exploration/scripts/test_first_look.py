"""Tests for the first look at a table. Each invented table carries one planted artefact or one real pattern."""
from contextlib import redirect_stderr, redirect_stdout
import csv
import io
import json
import math
from pathlib import Path
import random
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_look as look

YEARS = range(2015, 2024)


def panel(value, units=60, years=YEARS, **labels):
    """One row for each unit and year. `value` and the labels are functions of unit and year."""
    return [{"unit": f"u{u}", "year": str(t), "value": f"{value(u, t):.6f}",
             **{name: str(rule(u, t)) for name, rule in labels.items()}} for u in range(units) for t in years]


def noise(seed=3, spread=0.3):
    draw, seen = random.Random(seed), {}
    return lambda u, t: seen.setdefault((u, t), math.exp(draw.gauss(0, spread)))


def run(*args):
    out = io.StringIO()
    with patch.object(sys, "argv", ["first_look.py", *map(str, args)]), redirect_stdout(out), redirect_stderr(out):
        try:
            code = look.main()
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue()


class Structure(unittest.TestCase):
    def test_a_clean_table_raises_nothing(self):
        result = look.structure(panel(noise()), "year", ["unit"])
        self.assertEqual(result["checks"], [])
        self.assertEqual([p["period"] for p in result["periods"]], [str(t) for t in YEARS])

    def test_reserved_rows_are_only_counted(self):
        rows = panel(lambda u, t: 7777 if t == 2023 else 1 + u)
        rows[-1]["value"] = ""
        result = look.structure(rows, "year", ["unit"], "2023")
        self.assertEqual((result["rows"], result["reserved"]), (480, 60))
        self.assertEqual(result["periods"][-1], {"period": "2023", "rows": 60, "units": 60, "reserved": True,
                                                 "filled": {"unit": 60, "year": 60, "value": 59}})
        self.assertNotIn("7777", json.dumps(result) + look.show(result, "structure"))
        self.assertEqual(result["columns"]["value"]["distinct"], 60)

    def test_repeated_rows_and_repeated_keys(self):
        rows = panel(noise())
        rows += [dict(rows[0]), {**rows[1], "value": "5"}]
        text = " ".join(look.structure(rows, "year", ["unit"])["checks"])
        self.assertIn("1 rows repeat another row exactly", text)
        self.assertIn("1 combinations of unit+year have several rows that differ", text)

    def test_units_that_enter_and_leave(self):
        rows = [row for row in panel(noise()) if not (row["year"] >= "2020" and int(row["unit"][1:]) < 20)]
        result = look.structure(rows, "year", ["unit"])
        self.assertIn("2020: 0 units appear and 20 disappear, out of 60 in 2019", result["checks"][0])
        self.assertEqual(len(result["checks"]), 1)

    def test_a_change_of_source(self):
        rows = panel(noise(), source=lambda u, t: "both" if t < 2020 and u < 40 else "seller")
        checks = look.structure(rows, "year", ["unit"])["checks"]
        self.assertEqual(len(checks), 1)
        self.assertIn("2020: the mix of `source` changes (both 67% to 0%, seller 33% to 100%)", checks[0])

    def test_numeric_labels_are_compared_on_request(self):
        rows = panel(noise(), code=lambda u, t: 1 if t < 2020 else 2)
        self.assertEqual(look.structure(rows, "year", ["unit"])["checks"], [])
        self.assertEqual(len(look.structure(rows, "year", ["unit"], labels=["code"])["checks"]), 1)

    def test_periods_are_ordered_as_numbers(self):
        rows = panel(noise(), years=(9, 10, 11))
        self.assertEqual([p["period"] for p in look.structure(rows, "year", ["unit"], "10")["periods"]], ["9", "10", "11"])
        self.assertEqual(look.structure(rows, "year", ["unit"], "10")["rows"], 60)


class Ordinary(unittest.TestCase):
    def ask(self, rows, **options):
        return look.ordinary(rows, ["unit"], "year", "value", "2018", "2019", **options)

    def test_a_real_change_stands_out(self):
        draw = noise(spread=0.05)
        result = self.ask(panel(lambda u, t: draw(u, t) * (0.7 if t >= 2019 else 1)))
        self.assertEqual((result["ordinary"], result["as_large"], result["checks"]), (6, 0, []))
        self.assertAlmostEqual(result["excess"], math.log(0.7), delta=0.03)

    def test_choosing_small_units_creates_growth(self):
        result = self.ask(panel(noise()), high=0.85)
        event = next(pair for pair in result["pairs"] if pair["kind"] == "event")
        self.assertGreater(event["mean"], 0.2)
        self.assertGreater(result["as_large"], 0)
        self.assertLess(abs(result["both_periods"]["mean"]), 0.1)
        self.assertIn("Selection on the base period", " ".join(result["checks"]))

    def test_a_common_change_disappears_between_groups(self):
        draw = noise(spread=0.05)
        rows = panel(lambda u, t: draw(u, t) * (0.7 if t >= 2019 else 1), treated=lambda u, t: u % 2)
        result = self.ask(rows, group="treated")
        self.assertEqual(result["groups"], ["0", "1"])
        self.assertLess(abs(next(p for p in result["pairs"] if p["kind"] == "event")["mean"]), 0.05)

    def test_everyone_grew_in_the_event_year(self):
        draw = noise(spread=0.02)
        size = lambda u: 1 if u < 20 else 10
        result = self.ask(panel(lambda u, t: size(u) * draw(u, t) * (1.3 if t >= 2019 else 1)), high=5)
        self.assertEqual((result["as_large"], result["others"]["units"]), (0, 40))
        self.assertAlmostEqual(result["others"]["mean"], math.log(1.3), delta=0.02)
        self.assertIn("not special to the units chosen", " ".join(result["checks"]))
        special = self.ask(panel(lambda u, t: size(u) * draw(u, t) * (1.3 if t >= 2019 and u < 20 else 1)), high=5)
        self.assertEqual(special["checks"], [])
        self.assertIn("outside the size limits", look.show(special, "ordinary"))
        self.assertIsNone(self.ask(panel(noise())).get("others"))

    def test_the_rebound_is_not_an_ordinary_period(self):
        draw = noise(spread=0.02)
        result = self.ask(panel(lambda u, t: draw(u, t) * (0.5 if t == 2019 else 1)))
        kinds = {(p["from"], p["to"]): p["kind"] for p in result["pairs"]}
        self.assertEqual(kinds[("2019", "2020")], "touches the event")
        self.assertEqual((result["ordinary"], kinds[("2020", "2021")]), (6, "ordinary"))
        self.assertAlmostEqual(result["excess"], math.log(0.5), delta=0.03)

    def test_entry_and_exit_are_counted(self):
        rows = [row for row in panel(lambda u, t: 2) if not (row["unit"] == "u0" and row["year"] == "2018")]
        rows = [{**row, "value": "0"} if (row["unit"], row["year"]) == ("u1", "2019") else row for row in rows]
        event = next(p for p in self.ask(rows)["pairs"] if p["kind"] == "event")
        self.assertEqual((event["units"], event["entered"], event["left"]), (58, 1, 1))

    def test_few_ordinary_periods(self):
        rows = panel(noise(), years=(2018, 2019))
        self.assertIn("Fewer than three", self.ask(rows)["checks"][0])

    def test_unusable_input(self):
        rows = panel(noise(), group=lambda u, t: t % 2)
        cases = [(rows + [dict(rows[0])], {}, "two rows"), (rows, {"group": "group"}, "changes its group"),
                 (rows, {"start": "2019"}, "reserved"), ([], {}, "no rows")]
        for data, options, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.ask(data, **options)
        with self.assertRaisesRegex(ValueError, "after the base"):
            look.ordinary(rows, ["unit"], "year", "value", "2019", "2018")
        with self.assertRaisesRegex(ValueError, "No column named missing"):
            look.ordinary(rows, ["unit"], "year", "missing", "2018", "2019")


class Weights(unittest.TestCase):
    def rows(self, response, weight=lambda u: 1, units=30):
        draw = random.Random(5)
        out = []
        for u in range(units):
            for _ in range(4):
                x = draw.gauss(0, 1)
                out.append({"unit": f"u{u}", "x": f"{x:.6f}", "y": f"{response(u) * x + draw.gauss(0, .05):.6f}",
                            "w": str(weight(u)), "kind": "even" if u % 2 == 0 else "odd"})
        return out

    def test_known_values(self):
        rows = [{"x": x, "y": y, "w": w} for x, y, w in (("0", "1", "1"), ("1", "3", "1"), ("3", "4", "2"))]
        # Weighted means are 1.75 and 3. The weighted sums are 6 for x with y and 6.75 for x with itself.
        self.assertAlmostEqual(look.weights(rows, "y", "x", "w")["estimate"], 6 / 6.75)
        self.assertAlmostEqual(look.weights(rows, "y", None, "w")["estimate"], 3)
        self.assertAlmostEqual(look.weights(rows, "y")["estimate"], 8 / 3)

    def test_a_shared_response_raises_nothing(self):
        result = look.weights(self.rows(lambda u: -0.5), "y", "x", "w", ["unit"], "kind")
        self.assertEqual(result["checks"], [])
        self.assertAlmostEqual(result["difference"], 0, delta=0.03)

    def test_one_unit_carries_the_result(self):
        rows = self.rows(lambda u: 0.6 if u == 3 else -0.5, lambda u: 500 if u == 3 else 1)
        result = look.weights(rows, "y", "x", "w", ["unit"])
        self.assertGreater(result["estimate"], 0.3)
        self.assertLess(result["unweighted"], -0.3)
        self.assertEqual(result["without"][0]["unit"], "u3")
        text = " ".join(result["checks"])
        self.assertIn("Without u3 the result moves from", text)
        self.assertIn("u3 alone carries", text)
        self.assertLess(result["effective_units"], 3)

    def test_a_heavy_unit_at_the_centre_carries_no_slope(self):
        rows = self.rows(lambda u: -0.5) + [{"unit": "centre", "x": "0", "y": "0", "w": "5000", "kind": "even"}]
        result = look.weights(rows, "y", "x", "w", ["unit"])
        self.assertNotIn("centre", [item["unit"] for item in result["without"]])
        self.assertGreater(result["effective_units"], 10)
        self.assertEqual(look.weights(rows, "y", None, "w", ["unit"])["without"][0]["unit"], "centre")

    def test_a_small_average_hides_two_groups(self):
        result = look.weights(self.rows(lambda u: 0.5 if u % 2 else -0.52), "y", "x", None, ["unit"], "kind")
        self.assertLess(abs(result["estimate"]), 0.12)
        self.assertGreater(abs(result["difference"]), 0.9)
        self.assertIn("Opposite sign in kind=", " ".join(result["checks"]))

    def test_incomplete_rows_are_counted(self):
        rows = self.rows(lambda u: -0.5)
        rows[0]["y"], rows[1]["x"], rows[2]["w"], rows[3]["w"] = "", "nan", "-1", "n/a"
        result = look.weights(rows, "y", "x", "w", ["unit"])
        self.assertEqual((result["rows"], result["incomplete"]), (116, 4))

    def test_no_variation(self):
        rows = [{"x": "2", "y": str(i), "w": "1"} for i in range(5)]
        with self.assertRaisesRegex(ValueError, "do not vary"):
            look.weights(rows, "y", "x", "w")


class Example(unittest.TestCase):
    """The reference file quotes these results, so they are recomputed here."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.file = Path(cls.temp.name) / "harbours.csv"
        assert run("example", cls.file)[0] == 0
        cls.rows = look.read(cls.file)
        cls.text = (Path(look.__file__).resolve().parents[1] / "references" / "worked-example.md").read_text(encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def quoted(self, *values):
        for value in values:
            self.assertIn(f"{value:+.3f}".replace("-", "−"), self.text)

    def test_the_table_is_reproducible_and_never_overwritten(self):
        self.assertEqual([{k: str(v) for k, v in row.items()} for row in look.example()], self.rows)
        self.assertEqual(run("example", self.file)[0], 2)

    def test_the_northern_collapse_is_a_change_of_source(self):
        checks = look.structure(self.rows, "year", ["harbour", "kind"], "2024")["checks"]
        self.assertEqual(len(checks), 1)
        self.assertIn("`report`", checks[0])
        found = [look.ordinary(self.rows, ["harbour", "kind"], "year", name, "2020", "2021", "2024", group="region")
                 for name in ("price", "seller_price")]
        means = [next(p["mean"] for p in result["pairs"] if p["kind"] == "event") for result in found]
        self.assertEqual(found[0]["as_large"], 0)
        self.quoted(*means)

    def test_the_subsidy_is_a_return_to_normal(self):
        cod = [row for row in self.rows if row["kind"] == "cod"]
        result = look.ordinary(cod, ["harbour"], "year", "tonnes", "2019", "2020", "2024", high=300)
        self.assertEqual((result["as_large"], result["ordinary"]), (4, 6))
        self.quoted(next(p["mean"] for p in result["pairs"] if p["kind"] == "event"), result["both_periods"]["mean"])

    def test_one_harbour_hides_the_response(self):
        seen, _ = look.reserve(self.rows, "year", "2024")
        result = look.weights(seen, "price_change", "catch_change", "tonnes", ["harbour"])
        self.assertEqual(result["without"][0]["unit"], "H07")
        self.quoted(result["estimate"], result["unweighted"], result["without"][0]["estimate"])

    def test_cold_stores_survive_and_oysters_stay_flat(self):
        seen, _ = look.reserve(self.rows, "year", "2024")
        for kind in ("cod", "oyster"):
            part = [row for row in seen if row["kind"] == kind]
            result = look.weights(part, "price_change", "catch_change", None, ["harbour"], "cold_store")
            self.quoted(result["difference"], *(group["estimate"] for group in result["groups"].values()))


class CommandLine(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file = Path(self.temp.name) / "table.csv"
        rows = panel(noise(), kind=lambda u, t: "a" if u % 2 else "b")
        with self.file.open("w", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def test_each_mode_prints_and_saves(self):
        base = ("--time", "year", "--hold-out", "2023")
        for args in (("structure", self.file, "--key", "unit", *base),
                     ("ordinary", self.file, "--unit", "unit", "--value", "value", "--from", "2018", "--event", "2019",
                      "--where", "kind=a", *base),
                     ("weights", self.file, "--y", "value", "--unit", "unit", *base)):
            saved = Path(self.temp.name) / f"{args[0]}.json"
            code, text = run(*args, "--json", saved)
            self.assertEqual(code, 0, text)
            self.assertTrue(json.loads(saved.read_text(encoding="utf-8")))
            self.assertEqual(run(*args, "--json", saved)[0], 2, "an earlier result is never overwritten")

    def test_mistakes_stop_with_a_message(self):
        for args, message in ((("weights", self.file, "--y", "value", "--hold-out", "2023"), "needs --time"),
                              (("weights", self.file, "--y", "value", "--where", "absent=1"), "No column named absent"),
                              (("structure", Path(self.temp.name) / "none.csv", "--time", "year"), "none.csv")):
            with self.subTest(message=message):
                code, text = run(*args)
                self.assertEqual(code, 2)
                self.assertIn(message, text)


if __name__ == "__main__":
    unittest.main()
