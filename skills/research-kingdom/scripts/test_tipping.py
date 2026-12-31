"""The numbers on the page about system dynamics come from tipping.py."""
import unittest
from pathlib import Path

import tipping

PAGE = Path(__file__).resolve().parent.parent / "references" / "system-dynamics.md"


class TippingTests(unittest.TestCase):
    def test_the_limits_are_those_of_the_literature(self):
        back, over = tipping.limits()
        self.assertAlmostEqual(back, 1.79, places=2)
        self.assertAlmostEqual(over, 2.60, places=2)

    def test_two_states_exist_only_between_the_limits(self):
        for pressure, stable in ((1.5, [True]), (2.2, [True, False, True]), (3.0, [True])):
            self.assertEqual([kind for _, kind in tipping.states(pressure)], stable)

    def test_the_table_of_the_page(self):
        x, time, rows = tipping.states(1.0)[-1][0], 0.0, {}
        while time < 100.1:
            pressure = 1 + 0.02 * time
            rows[round(time, 2)] = (pressure, x, pressure * x * x / (1 + x * x))
            x += 0.05 * tipping.change(x, pressure)
            time += 0.05
        page = PAGE.read_text(encoding="utf-8")
        for year in (0, 80, 90, 100):
            row = rows[float(year)]
            self.assertIn(f"| {year} | " + " | ".join(f"{value:.1f}" for value in row) + " |", page)
        self.assertAlmostEqual(max(row[2] for row in rows.values()), rows[90.0][2], places=1)

    def test_the_last_moment_moves_with_the_cut_and_the_delay(self):
        self.assertEqual([round(tipping.last_moment(2.0, delay)) for delay in (0, 10, 20)], [97, 87, 77])
        self.assertIsNone(tipping.last_moment(1.5))


class ChoiceTests(unittest.TestCase):
    def test_the_easy_choices_go_first(self):
        page = PAGE.read_text(encoding="utf-8")
        for year in (80, 84, 86, 88):
            self.assertIn(f"| {year} | {tipping.mildest(year, 10):.1f} |", page)
        self.assertAlmostEqual(tipping.mildest(95, 10), tipping.limits()[0], places=1)


if __name__ == "__main__":
    unittest.main()
