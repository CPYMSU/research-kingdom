"""Tests for the drawing modules. Each fault is planted in a small figure, and a clean figure has to pass."""
from contextlib import redirect_stdout
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import re
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import numpy as np
    import diagrams as dg
    import figstyle as fs
    import forms
except ImportError as missing:
    fs, reason = None, f"needs numpy and matplotlib: {missing}"
else:
    reason = ""
needs_matplotlib = unittest.skipUnless(fs, reason)


def panel(height=1.6, width=3.0):
    """A small clean figure with one line, one name and a caption for the axis."""
    fig = fs.figure(height, width=width)
    ax = fs.axes_at(fig, 0.5, 0.4, width - 0.7, height - 0.7)
    ax.set(xlim=(0, 10), ylim=(0, 10), xlabel="Month")
    ax.plot([0, 10], [1, 6], color=fs.BLUE)
    return fig, ax


def faults(fig, **options):
    found = " | ".join(fs.inspect(fig, **options))
    fs.plt.close(fig)
    return found


@needs_matplotlib
class Numbers(unittest.TestCase):
    def test_rounding_signs_and_thousands(self):
        self.assertEqual(fs.num(26.95), "27.0")
        self.assertEqual(fs.num(2.5, 0), "3")
        self.assertEqual(fs.num(-2.5, 0), "\u22123")
        self.assertEqual(fs.num(-0.04), "0.0")
        self.assertEqual(fs.num(1234567.8, 0), "1,234,568")
        self.assertEqual(fs.num(0.1234, 1, signed=True, scale=100), "+12.3")
        self.assertEqual(fs.num(0, 0, signed=True), "0")

    def test_which_numbers_a_label_contains(self):
        self.assertEqual(fs.numbers("1,204 towns in 2019, 48 of them near $E_0$ and $Q_{10}$"), ["1,204", "48"])
        self.assertEqual(fs.numbers("\u221212.5%"), ["12.5"])
        self.assertEqual(fs.numbers("index (2015 = 100), up 100"), ["100"])

    def test_facts_fill_labels_and_captions(self):
        facts = fs.Facts({"price": {"peak": 137.4, "low": -3.6}, "rows": [[1, 2], [3, 4.26]]})
        self.assertEqual(facts["rows.1.1"], 4.26)
        self.assertEqual(facts.text("price.peak", 0, signed=True, unit="%"), "+137%")
        self.assertEqual(facts.fill("Up {price.peak:0}%, then {price.low:+1}; {rows.1.1}."), "Up 137%, then \u22123.6; 4.3.")
        self.assertEqual(facts.printed, {"137": {"price.peak"}, "3.6": {"price.low"}, "4.3": {"rows.1.1"}})
        self.assertEqual(facts.typed("Up {price.peak:0}% in 2019 for 48 towns"), ["48"])
        with self.assertRaises(KeyError):
            facts.fill("{price.none}")

    def test_spread_keeps_order_and_distance(self):
        self.assertEqual(fs.spread([0, 0], 2), [-1, 1])
        self.assertEqual(fs.spread([0, 5, 9], 2), [0, 5, 9])
        moved = fs.spread([1.0, 1.1, 1.2, 7.0, 7.1], 1.0)
        self.assertTrue(all(b - a >= 1 - 1e-9 for a, b in zip(moved, moved[1:])))
        self.assertAlmostEqual(sum(moved[:3]) / 3, 1.1)


@needs_matplotlib
class Faults(unittest.TestCase):
    def test_a_clean_figure_passes(self):
        fig, ax = panel()
        fs.label(ax, 2, 8, "price", dx=2)
        fs.letters(fig, [ax], ["What happened"])
        self.assertEqual(faults(fig), "")

    def test_a_text_beyond_the_canvas(self):
        fig, ax = panel()
        fs.label(ax, 10, 6, "a very long name at the end of the line", dx=4)
        self.assertRegex(faults(fig), r"beyond the right edge")

    def test_two_texts_that_touch(self):
        fig, ax = panel()
        fs.label(ax, 3, 8, "wheat")
        fs.label(ax, 3.3, 8.1, "barley")
        self.assertIn("two texts touch: 'wheat' and 'barley'", faults(fig))

    def test_a_line_through_a_text(self):
        for halo, expected in ((False, "something touches the text 'price'"), (True, "")):
            with self.subTest(halo=halo):
                fig, ax = panel()
                fs.label(ax, 5, 3.5, "price", halo=halo)
                self.assertEqual(faults(fig), expected)

    def test_a_line_beside_the_last_letter(self):
        for gap, expected in ((0.3, "something touches the text 'price'"), (1.6, "")):
            with self.subTest(gap=gap):
                fig, ax = panel()
                name = fs.label(ax, 3, 8, "price")
                fig.canvas.draw()
                edge = name.get_window_extent().x1 + gap * fig.dpi / 72
                x = ax.transData.inverted().transform((edge, 0))[0]
                ax.plot([x, x], [7, 9], color=fs.MUTED, lw=0.5)
                self.assertEqual(faults(fig), expected)

    def test_a_pointer_through_a_name_counts_even_with_a_halo(self):
        fig, ax = panel()
        fs.label(ax, 3, 8, "wheat", halo=True)
        ax.annotate("rye", (1, 8), xytext=(6, 8), va="center", arrowprops=dict(arrowstyle="-", color=fs.MUTED, lw=0.4))
        self.assertIn("something touches the text 'wheat'", faults(fig))

    def test_a_pale_text_and_a_text_on_a_dark_area(self):
        fig, ax = panel()
        fs.label(ax, 3, 8, "pale", color=fs.GREY)
        self.assertRegex(faults(fig), r"the text 'pale' is pale: contrast 2\.\d")
        fig, ax = panel()
        ax.axhspan(7, 10, color=fs.INK, lw=0)
        fs.label(ax, 3, 8.5, "dark")
        self.assertIn("the text 'dark' is pale", faults(fig))

    def test_data_beyond_the_axis_limits(self):
        fig, ax = panel()
        ax.scatter([5, 5, 5], [5, 12, float("nan")], color=fs.GREY)
        ax.plot([2, 4], [11, 11], color=fs.INK, clip_on=False)  # drawn above the panel on purpose
        fs.zero_line(ax)
        self.assertEqual(faults(fig), "the axis limits cut off 1 data point")
        fig, ax = panel()
        ax.set(xlim=(0, 8), ylim=(2, 10))
        self.assertEqual(faults(fig), "the axis limits cut off 2 data points")

    def test_a_small_text(self):
        fig, ax = panel()
        fs.label(ax, 3, 8, "tiny", fontsize=5)
        self.assertIn("the text 'tiny' is smaller than 6.0 pt", faults(fig))

    def test_an_axis_with_a_multiplier(self):
        fig, ax = panel()
        ax.set_ylim(0, 4e7)
        self.assertIn("multiplier", faults(fig))

    def test_a_number_that_was_typed(self):
        facts = fs.Facts({"peak": 41.6})
        fig, ax = panel()
        fs.label(ax, 2, 8, facts.text("peak", 0, unit="%"))
        fs.label(ax, 6, 8, "37%")
        self.assertEqual(faults(fig, facts=facts), "typed by hand: 37 in '37%'")

    def test_an_accepted_text_passes(self):
        fig, ax = panel()
        fs.label(ax, 5, 3.5, "price")
        ax.set_ylim(0, 5.5)
        self.assertEqual(faults(fig, accept=("price", "the axis limits cut off 1 data point")), "")


@needs_matplotlib
class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)

    def save(self, name, text="price", x=2, **options):
        fig, ax = panel()
        fs.label(ax, x, 8, text, dx=2)
        shown = io.StringIO()
        with redirect_stdout(shown):
            record = fs.save(fig, name, self.out, dpi=options.pop("dpi", 200), **options)
        return record, shown.getvalue()

    def test_the_same_data_give_the_same_files(self):
        first, _ = self.save("one")
        second, _ = self.save("two")
        self.assertEqual(list(first["files"].values()), list(second["files"].values()))
        for name, checksum in first["files"].items():
            self.assertEqual(hashlib.sha256((self.out / name).read_bytes()).hexdigest(), checksum)

    def test_size_fonts_and_letters(self):
        self.save("one")
        png = (self.out / "one.png").read_bytes()
        self.assertEqual(struct.unpack(">II", png[16:24]), (600, 320))
        self.assertEqual(struct.unpack(">I", png[png.find(b"pHYs") + 4:][:4])[0], round(200 / 0.0254))
        self.assertNotIn(b"/Type3", (self.out / "one.pdf").read_bytes())
        svg = (self.out / "one.svg").read_text(encoding="utf-8")
        self.assertNotIn("<text", svg)
        self.assertRegex(svg, r'<svg[^>]*width="216pt"')

    def test_a_fault_stops_the_figure(self):
        with self.assertRaisesRegex(fs.FigureError, "beyond the right edge"):
            self.save("one", text="a very long name that cannot fit into the figure", x=8)
        self.assertEqual(list(self.out.iterdir()), [])
        record, shown = self.save("one", text="a very long name that cannot fit into the figure", x=8, strict=False)
        self.assertTrue(record["problems"] and (self.out / "one.pdf").exists())
        self.assertIn("  - the drawing reaches", shown)

    def test_the_record_names_the_source_of_each_number(self):
        facts = fs.Facts({"price": {"peak": 41.6}})
        self.save("one", text=facts.text("price.peak", 0, signed=True, unit="%"), facts=facts, formats=("png",))
        record = json.loads((self.out / "one.json").read_text(encoding="utf-8"))
        self.assertEqual(record["numbers"], {"42": ["price.peak"]})
        self.assertEqual((record["width_in"], record["height_in"]), (3.0, 1.6))


@needs_matplotlib
class Forms(unittest.TestCase):
    def setUp(self):
        self.fig, self.ax = panel()
        self.addCleanup(fs.plt.close, self.fig)

    def test_the_drawn_slope_is_the_coefficient(self):
        draw = np.random.default_rng(1)
        other = draw.normal(size=(80, 2))
        x = other @ [0.5, -1] + draw.normal(size=80)
        y = 2 + 0.7 * x + other @ [1.5, 0.3] + draw.normal(size=80)
        full = np.linalg.lstsq(np.column_stack([np.ones(80), x, other]), y, rcond=None)[0][1]
        self.assertAlmostEqual(forms.partial(y, x, other)[2], full, places=10)
        self.assertNotAlmostEqual(forms.partial(y, x)[2], full, places=2)

    def test_means_of_equal_groups(self):
        x, y = np.array([3.0, 1, 2, 4]), np.array([30.0, 10, 20, 40])
        self.assertEqual([list(v) for v in forms.bins(x, y, 2)], [[1.5, 3.5], [15, 35]])

    def test_points_of_a_strip_do_not_touch(self):
        values = np.random.default_rng(2).normal(size=60)
        side = forms.swarm(values, 0.1, 0.2)
        gaps = [((side[i] - side[j]) / 0.1) ** 2 + ((values[i] - values[j]) / 0.2) ** 2
                for i, j in itertools.combinations(range(60), 2)]
        self.assertGreaterEqual(min(gaps), 1 - 1e-6)

    def test_points_beyond_the_frame_are_drawn_and_counted(self):
        before = len(self.ax.collections)
        self.assertEqual(forms.edge_points(self.ax, [1, 5, 12, -3], [1, 14, 5, 5]), 3)
        drawn = sum(len(c.get_offsets()) for c in self.ax.collections[before:])
        self.assertEqual(drawn, 4)

    def test_a_bridge_has_to_add_up(self):
        forms.bridge(self.ax, ("before", 100), [("pass", -41), ("mills", 21)], ("after", 80), digits=0)
        with self.assertRaisesRegex(fs.FigureError, "show the difference as a part"):
            forms.bridge(self.ax, ("before", 100), [("pass", -41)], ("after", 80), digits=0)
        with self.assertRaisesRegex(fs.FigureError, "print another decimal"):
            forms.bridge(self.ax, ("before", 10.4), [("pass", 10.4)], ("after", 20.8), digits=0)

    def test_equal_flows_are_equally_thick(self):
        table = [[10, 0], [5, 25]]
        forms.flows(self.ax, table, ["north", "south"], ["town", "port"], (fs.BLUE, fs.GREEN), total=80)
        bars = [p for p in self.ax.patches if hasattr(p, "get_height")]
        thick = [p.get_height() for p in bars]
        self.assertAlmostEqual(thick[0] / thick[1], 10 / 30)
        self.assertAlmostEqual(sum(thick[:2]), sum(thick[2:]))
        self.assertAlmostEqual(sum(thick[:2]), 0.93 * 40 / 80)
        self.assertEqual([t.get_text() for t in self.ax.texts], ["north 10", "south 30", "town 15", "port 25"])

    def test_missing_cells_stay_empty(self):
        left = forms.states(self.ax, [[-1, 0, 1, math.nan]], ["salt"], {0: "1"}, breaks=(2,))
        self.assertEqual(left, [0, 1, 2.5, 3.5])
        colours = [fs.mcolors.to_hex(p.get_facecolor()) for p in self.ax.patches[-4:]]
        self.assertEqual(colours, [fs.SKY.lower(), "#dedede", "#4a4a4a", "#ffffff"])


@needs_matplotlib
class Names(unittest.TestCase):
    def check(self, fig):
        found = fs.collisions(fig)
        fs.plt.close(fig)
        self.assertEqual((found["overlap"], found["crossed"]), ([], []))

    def test_names_beside_points_stay_clear(self):
        draw = np.random.default_rng(4)
        names = [a + b for a in ("Ald", "Bren", "Cor", "Dun") for b in ("wick", "holt", "ley")]
        points = {name: tuple(draw.normal(5, 2, 2)) for name in names}
        fig = fs.figure(2.6, width=3.4)
        ax = fs.axes_at(fig, 0.3, 0.3, 3.0, 2.2)
        ax.set(xlim=(0, 10), ylim=(0, 10))
        ax.plot([p[0] for p in points.values()], [p[1] for p in points.values()], "o", color=fs.BLUE)
        failed = fs.point_labels(ax, points)
        self.assertEqual(sorted(failed + [t.get_text() for t in ax.texts]), sorted(points))
        self.assertLess(len(failed), 4)
        self.check(fig)

    def test_names_at_line_ends_stay_in_order(self):
        fig, ax = panel()
        fs.end_labels(ax, [(10, 6.0, "rye"), (10, 6.1, "oats"), (10, 6.2, "salt")], dx=3)
        across = [fs.Text.get_window_extent(t) for t in ax.texts]  # the names without their pointers
        self.assertEqual([t.get_text() for t in ax.texts], ["rye", "oats", "salt"])
        self.assertEqual(len({round(box.x0) for box in across}), 1)
        self.check(fig)


@needs_matplotlib
class Diagrams(unittest.TestCase):
    def test_the_equilibrium_of_a_supply_loss(self):
        eta, supply, lost = 0.35, 0.9, 0.4
        demand = lambda q: q ** (-1 / eta)  # noqa: E731
        q, p = dg.meet(demand, lambda q: (q / (1 - lost)) ** (1 / supply), 0.2, 1.7)
        self.assertAlmostEqual(p, (1 - lost) ** (-1 / (eta + supply)), places=9)
        self.assertAlmostEqual(q, p ** -eta, places=9)
        with self.assertRaisesRegex(fs.FigureError, "do not cross"):
            dg.meet(demand, lambda q: 50 + q, 0.5, 1)

    def test_the_names_of_the_equilibria_stay_clear(self):
        for lost, eta in itertools.product((0.2, 0.4), (0.35, 1.8)):
            with self.subTest(lost=lost, eta=eta):
                demand = lambda q: q ** (-1 / eta)  # noqa: E731
                new = lambda q: q / (1 - lost)  # noqa: E731
                fig = fs.figure(2.4, width=3.4)
                ax = fs.axes_at(fig, 0.35, 0.35, 2.9, 1.95)
                dg.textbook(ax, (0, 1.75), (0, 2.05), "Q", "P")
                points = {"$E_0$": (1.0, 1.0), "$E_1$": dg.meet(demand, new, 0.2, 1.7)}
                dg.curve(ax, demand, 0.3, 1.6)
                dg.curve(ax, lambda q: q, 0.1, 1.6, "old")
                dg.curve(ax, new, 0.1, 1.6, "new")
                dg.before(ax, *points["$E_0$"])
                dg.after(ax, *points["$E_1$"])
                dg.name_points(ax, points)
                self.assertEqual(faults(fig), "")

    def test_the_areas_add_up_in_every_direction(self):
        for new in ((0.7, 1.5), (1.4, 0.8), (0.8, 0.7), (1.3, 1.2)):
            with self.subTest(new=new):
                fig, ax = panel()
                old = len(ax.patches)
                parts = dg.spending(ax, (1.0, 1.0), new)
                self.assertAlmostEqual(sum(parts.values()), new[0] * new[1] - 1)
                same, price, quantity = (p.get_width() * p.get_height() for p in ax.patches[old:])
                self.assertAlmostEqual(price, abs(parts["price"]))
                self.assertAlmostEqual(quantity, abs(parts["quantity"]))
                fs.plt.close(fig)


@needs_matplotlib
class Texts(unittest.TestCase):
    """The instructions of the Skill name real functions, and their first example runs."""
    ROOT = Path(__file__).resolve().parents[1]

    def test_functions_named_in_the_texts_exist(self):
        modules = {"fs": fs, "forms": forms, "diagrams": dg, "dg": dg}
        for path in (self.ROOT / "SKILL.md", *sorted((self.ROOT / "references").glob("*.md"))):
            for module, name in re.findall(r"\b(fs|forms|diagrams|dg)\.([a-z_]+)", path.read_text(encoding="utf-8")):
                if name not in ("py", "md"):  # a file of that name
                    self.assertTrue(hasattr(modules[module], name), f"{path.name}: {module}.{name}")

    def test_the_first_example_runs(self):
        code = re.search(r"```python\n(.*?)```", (self.ROOT / "SKILL.md").read_text(encoding="utf-8"), re.S)[1]
        price = [100] * 12 + [180, 215, 230, 235, 237, 232, 228, 220, 150, 120, 108, 101]
        with tempfile.TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            (Path(folder) / "facts.json").write_text('{"price": {"peak": 137.2}}')
            code = code.replace('"facts.json"', "folder + '/facts.json'").replace('"figures"', "folder")
            exec(code, {"folder": folder, "months": range(1, 25), "price": price})
            self.assertEqual(json.loads((Path(folder) / "fig1_episode.json").read_text())["numbers"], {"137": ["price.peak"]})


if __name__ == "__main__":
    unittest.main()
