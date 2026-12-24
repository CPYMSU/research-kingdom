"""One drawing style for all the figures of a paper.

Copy this file next to the figure scripts of a project, so that the project can be redrawn without the Skill.

    import figstyle as fs
    fs.setup(width=6.5)                        # printed width in inches, measured in the manuscript
    facts = fs.Facts("facts.json")             # the numbers that the analysis wrote
    fig = fs.figure(2.5)
    a, b = fs.row(fig, 2, bottom=0.45, height=1.65)
    ...
    fs.letters(fig, [a, b], ["What happened", "Who was affected"])
    fs.save(fig, "fig1_episode", "figures", facts=facts)

save() stops when something leaves the canvas, the axis limits cut off data, two texts touch, a line touches a text, a text
is too small or too pale to read, or a number in the figure was typed by hand. It needs numpy and matplotlib.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import colors as mcolors  # noqa: E402
from matplotlib import font_manager, patheffects  # noqa: E402
from matplotlib.collections import LineCollection, PathCollection  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.text import Annotation, Text  # noqa: E402
from matplotlib.transforms import ScaledTranslation  # noqa: E402

# ---------------------------------------------------------------- the values that every figure shares
INK, MUTED, GREY, LIGHT, SHADE = "#1a1a1a", "#5c5c5c", "#b3b3b3", "#d4d4d4", "#efefef"
BLUE, VERMILLION, GREEN = "#0072B2", "#D55E00", "#009E73"  # these three stay apart in every pairing
ORANGE, PURPLE, SKY = "#E69F00", "#CC79A7", "#56B4E9"  # orange and sky are too pale for lines on white: fills only
CATEGORICAL = (BLUE, VERMILLION, GREEN, PURPLE, ORANGE, SKY)

OLD = dict(color="#8c8c8c", lw=1.1, ls=(0, (4, 2.4)))  # the curve before the change, or a benchmark
NEW = dict(color=VERMILLION, lw=1.3)  # the curve that moved
SAME = dict(color=INK, lw=1.25)  # the curve that did not move
GUIDE = dict(color=MUTED, lw=0.6, ls=(0, (2.4, 1.8)))  # from a point to the axes
MINUS = "\u2212"
TALL = 3.5  # inches: a taller figure in the text often leaves a hole in the page before it
HALO = [patheffects.withStroke(linewidth=2.0, foreground="white")]

FONTS = ("Arial", "Helvetica", "Liberation Sans", "Arimo", "Nimbus Sans", "DejaVu Sans")
PAGE = {"width": 6.5, "font": None, "size": 7.5}


class FigureError(RuntimeError):
    """The figure has a fault that a reader would see."""


def setup(width=6.5, font=None, size=7.5):
    """Set the printed width in inches and the type for all later figures. Returns the name of the font in use."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    if font and font not in installed:
        raise FigureError(f"the font {font!r} is not installed")
    chosen = font or next(f for f in FONTS if f in installed)  # matplotlib ships DejaVu Sans
    PAGE.update(width=float(width), font=chosen, size=float(size))
    plt.rcParams.update({
        "font.family": chosen, "font.size": size, "axes.labelsize": size, "axes.titlesize": size,
        "xtick.labelsize": size - 0.5, "ytick.labelsize": size - 0.5, "legend.fontsize": size - 0.5,
        "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK, "xtick.color": INK, "ytick.color": INK,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.5,
        "ytick.minor.width": 0.5, "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5,
        "ytick.minor.size": 1.5, "xtick.direction": "out", "ytick.direction": "out", "axes.labelpad": 3,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False, "axes.unicode_minus": True,
        "axes.formatter.useoffset": False, "axes.prop_cycle": matplotlib.cycler(color=list(CATEGORICAL)),
        "lines.linewidth": 1.2, "lines.markersize": 3.8, "patch.linewidth": 0.5, "hatch.linewidth": 0.5,
        "legend.frameon": False, "legend.handlelength": 1.6, "legend.handletextpad": 0.5, "legend.borderaxespad": 0.2,
        "mathtext.fontset": "custom", "mathtext.rm": chosen, "mathtext.it": f"{chosen}:italic",
        "mathtext.bf": f"{chosen}:bold", "mathtext.sf": chosen, "pdf.fonttype": 42, "ps.fonttype": 42,
        "svg.fonttype": "path", "svg.hashsalt": "research-figures", "figure.dpi": 100, "savefig.dpi": 600,
        "savefig.facecolor": "white", "figure.facecolor": "white", "axes.facecolor": "white"})
    return chosen


def tint(color, share=0.2):
    """A pale version of a colour for areas and context marks: `share` of the colour, the rest white."""
    rgb = np.array(mcolors.to_rgb(color))
    return mcolors.to_hex(1 - share * (1 - rgb))


# ---------------------------------------------------------------- layout, always in inches at print size
def figure(height, width=None):
    """An empty canvas at the size it will be printed. Nothing is cropped or scaled afterwards."""
    return plt.figure(figsize=(width or PAGE["width"], height))


def axes_at(fig, left, bottom, width, height, **options):
    """A panel placed in inches from the lower left corner of the canvas."""
    w, h = fig.get_size_inches()
    return fig.add_axes([left / w, bottom / h, width / w, height / h], **options)


def row(fig, count, bottom, height, left=0.55, right=0.12, gap=0.62, widths=None):
    """Panels side by side. The same call gives the same positions in every figure. `widths` are relative."""
    shares = np.array(widths if widths is not None else [1.0] * count, dtype=float)
    room = fig.get_size_inches()[0] - left - right - gap * (count - 1)
    panels, x = [], left
    for share in shares / shares.sum():
        panels.append(axes_at(fig, x, bottom, room * share, height))
        x += room * share + gap
    return panels


def letters(fig, axes, headings=None, rise=0.08):
    """Bold lower-case panel letters, aligned with the outermost label of each panel, each with a short heading."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width, height = fig.get_size_inches()
    line = 1.2 * PAGE["size"] / 72 / height
    for i, ax in enumerate(axes):
        x = max(ax.get_tightbbox(renderer).x0 / fig.bbox.width, 0.004)
        y = ax.get_position().y1 + rise / height
        parts = headings[i].split("\n") if headings else [""]
        fig.text(x, y + (len(parts) - 1) * line, "abcdefghijkl"[i], fontsize=PAGE["size"] + 1.5, fontweight="bold",
                 va="baseline")
        for k, part in enumerate(parts):
            if part:
                fig.text(x + 0.155 / width, y + (len(parts) - 1 - k) * line, part, va="baseline")


def bare(ax, left=False, bottom=False):
    """Remove the spine and the tick marks on the sides where a scale would add nothing."""
    for side, axis, keep in (("left", "y", left), ("bottom", "x", bottom)):
        if not keep:
            ax.spines[side].set_visible(False)
            ax.tick_params(axis=axis, length=0)


# ---------------------------------------------------------------- numbers
def num(value, digits=1, signed=False, scale=1.0):
    """A number for a label, rounded half up as readers round (26.95 becomes 27.0), with a true minus sign."""
    step = Decimal(1).scaleb(-digits)
    rounded = Decimal(repr(round(float(value) * scale, 9))).quantize(step, rounding=ROUND_HALF_UP)
    text = f"{abs(rounded):,}"
    if rounded < 0:
        return MINUS + text
    return "+" + text if signed and rounded > 0 else text


def numbers(text):
    """The numbers in a label, without signs. Subscripts, four-digit years and the base of an index do not count."""
    text = re.sub(r"[_^](?:\{[^}]*\}|.)|= ?100\b(?![.,]\d)", "", text)
    found = [n.rstrip(",") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)]
    return [n for n in found if not re.fullmatch(r"(?:1[89]|20)\d\d", n)]


class Facts:
    """The numbers behind the figures, read from the file that the analysis wrote.

    facts["episode.price.peak"] gives a value. facts.text("episode.price.peak", 0, signed=True, unit="%") gives the label
    and remembers it, so that save() can tell a number from the analysis from a number typed by hand."""

    def __init__(self, source):
        self.data = source if isinstance(source, dict) else json.loads(Path(source).read_text(encoding="utf-8"))
        self.printed = {}

    def __getitem__(self, key):
        value = self.data
        for part in key.split("."):
            value = value[int(part)] if isinstance(value, list) else value[part]
        return value

    def text(self, key, digits=1, signed=False, scale=1.0, unit=""):
        label = num(self[key], digits, signed, scale)
        self.printed.setdefault(label.lstrip("+" + MINUS), set()).add(key)
        return label + unit

    def register(self, digits, *keys):
        """Numbers that a drawing function prints by itself, for example the totals of forms.bridge()."""
        for key in keys:
            self.text(key, digits)

    SLOT = re.compile(r"\{([\w.]+)(?::(\+?)(\d))?\}")

    def fill(self, template):
        """Fill a caption. {price.peak} prints that fact with one decimal and {price.peak:+0} with a sign and none."""
        return self.SLOT.sub(lambda m: self.text(m[1], int(m[3] or 1), signed=bool(m[2])), template)

    def typed(self, template):
        """The numbers that somebody typed into a caption template instead of naming a fact."""
        return numbers(self.SLOT.sub(" ", template))


# ---------------------------------------------------------------- axes
def years_axis(ax, first, last, labelled, margin=0.6):
    """A tick for every year and a label for the years named."""
    ax.set_xlim(first - margin, last + margin)
    ax.set_xticks(list(labelled), [str(y) for y in labelled])
    ax.set_xticks([y for y in range(first, last + 1) if y not in set(labelled)], minor=True)


def percent_axis(ax, percents, axis="y"):
    """For data in log points: ticks at round percentage changes, so that the axis reads in per cent."""
    ticks = [math.log1p(p / 100) for p in percents]
    getattr(ax, f"set_{axis}ticks")(ticks, [num(p, 0, signed=True) for p in percents])


def zero_line(ax, value=0.0, axis="y", **style):
    """A quiet line at the value that means no change."""
    style = {"color": GREY, "lw": 0.6, "zorder": 0.5, **style}
    return (ax.axhline if axis == "y" else ax.axvline)(value, **style)


def period(ax, start, end, name=None, **style):
    """Shade a dated period and name it at the top of the panel."""
    ax.axvspan(start, end, color=SHADE, lw=0, zorder=0)
    if name:
        ax.annotate(name, ((start + end) / 2, 1), xycoords=("data", "axes fraction"), xytext=(0, -2),
                    textcoords="offset points", ha="center", va="top",
                    **{"color": MUTED, "fontsize": PAGE["size"] - 0.5, "linespacing": 1.15, **style})


# ---------------------------------------------------------------- names beside the marks
def label(ax, x, y, text, dx=0.0, dy=0.0, halo=False, **style):
    """A text beside a data point, moved by dx and dy points. A white halo lets it stand on a line."""
    style = {"fontsize": PAGE["size"] - 0.5, "ha": "left" if dx > 0 else "right" if dx < 0 else "center",
             "va": "center" if dy == 0 else "bottom" if dy > 0 else "top", "linespacing": 1.15, **style}
    if halo:
        style["path_effects"] = HALO
    return ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", annotation_clip=False, **style)


def key(ax, entries, x=0.0, y=1.0, dx=0.0, dy=0.0, column=False, gap=14.0, fontsize=None):
    """A legend in a row or in a column. It starts dx and dy points from the place (x, y) of the panel in axes fractions.

    An entry is (style, name), and style holds the arguments of plot() for one mark or for one line."""
    size = fontsize or PAGE["size"] - 0.5
    fig = ax.figure
    points = fig.dpi_scale_trans + ScaledTranslation(x, y, ax.transAxes)
    renderer = fig.canvas.get_renderer()
    for style, name in entries:
        long = 0 if "marker" in style else 13
        ends = [dx / 72, (dx + long) / 72] if long else [dx / 72]
        ax.plot(ends, [dy / 72] * len(ends), clip_on=False, transform=points, scalex=False, scaley=False, zorder=8, **style)
        text = ax.text((dx + long + (4 if long else 6)) / 72, dy / 72, name, transform=points, va="center",
                       fontsize=size, zorder=8)
        if column:
            dy -= 1.45 * size
        else:
            dx += long + 6 + text.get_window_extent(renderer).width * 72 / fig.dpi + gap


def spread(values, gap):
    """Move sorted positions as little as possible so that neighbours are at least `gap` apart."""
    blocks = []
    for i, value in enumerate(values):
        blocks.append([value - i * gap, 1])
        while len(blocks) > 1 and blocks[-2][0] >= blocks[-1][0]:
            mean, count = blocks.pop()
            total = blocks[-1][0] * blocks[-1][1] + mean * count
            blocks[-1] = [total / (blocks[-1][1] + count), blocks[-1][1] + count]
    flat = [mean for mean, count in blocks for _ in range(count)]
    return [base + i * gap for i, base in enumerate(flat)]


def end_labels(ax, items, dx=5.0, spacing=1.3, **style):
    """Name each line at its right-hand end. Set the axis limits first. Items are (x, y, text).

    Names stay in the order of their lines. A name that had to move is joined to its line by a hairline."""
    size = style.pop("fontsize", PAGE["size"] - 0.5)
    per_point = ax.figure.dpi / 72
    items = sorted(items, key=lambda item: ax.transData.transform(item[:2])[1])
    heights = [ax.transData.transform((x, y))[1] / per_point for x, y, _ in items]
    lines = max(text.count("\n") + 1 for _, _, text in items)
    moves = [new - old for old, new in zip(heights, spread(heights, spacing * size * lines))]
    far = [abs(move) > 0.35 * size for move in moves]
    for (x, y, text), move, joined in zip(items, moves, far):
        arrow = dict(arrowstyle="-", color=GREY, lw=0.5, shrinkA=1, shrinkB=2.5, relpos=(0, 0.5)) if joined else None
        ax.annotate(text, (x, y), xytext=(dx + 7 * any(far), move), textcoords="offset points", va="center", ha="left",
                    fontsize=size, linespacing=1.1, annotation_clip=False, arrowprops=arrow, **style)


def point_labels(ax, points, fontsize=None, marker=2.6):
    """Names for points that clear marks, lines, edges of areas, pointers, the frame and each other. Set the limits first.

    `points` maps a name to its (x, y). `marker` is the radius of the marks in points. The result lists the names that
    found no free place, so the caller can widen the panel or name fewer points."""
    size = fontsize or PAGE["size"] - 1
    fig = ax.figure
    fig.canvas.draw()
    renderer, unit = fig.canvas.get_renderer(), fig.dpi / 72
    place = ax.transData.transform
    marks = [(*place(p), marker + 0.8) for p in points.values()]  # each obstacle with the distance to keep, in points
    paths = [(line.get_transform().transform(line.get_xydata()), line.get_linewidth()) for line in ax.lines]
    for group in ax.collections:
        if isinstance(group, LineCollection):
            paths += [(group.get_transform().transform(s), group.get_linewidth()[0]) for s in group.get_segments()]
        elif group.get_offset_transform() == ax.transData:
            marks += [(*place(p), marker + 0.8) for p in np.asarray(group.get_offsets(), dtype=float)]
    for patch in ax.patches:
        outline = patch.get_transform().transform_path(patch.get_path())
        paths += [(polygon, 0) for polygon in outline.to_polygons(closed_only=False)]
    marks = np.array([m for m in marks if np.isfinite(m).all()])
    lines = []
    for path, thick in paths:
        for start, end in zip(path[:-1], path[1:]):
            if np.isfinite([start, end]).all():
                count = max(2, int(np.hypot(*(end - start)) / unit))
                lines += [(x, y, thick / 2 + 1) for x, y in start + (end - start) * np.linspace(0, 1, count)[:, None]]
    across, up, reach = np.array([*marks, *lines]).T
    reach = reach * unit
    frame = ax.get_window_extent(renderer)
    taken = [t.get_window_extent(renderer) for t in ax.texts if t.get_text().strip()]
    taken = [(b.x0, b.y0, b.x1, b.y1) for b in taken]
    angles = sorted(range(0, 360, 15), key=lambda a: (a % 90 > 0, a % 180 > 0, abs((a + 45) % 90 - 45)))

    def choices(name):
        trial = ax.text(0, 0, name, fontsize=size)
        box = trial.get_window_extent(renderer)
        trial.remove()
        w, h, (px, py) = box.width, box.height, place(points[name])
        for distance in (1.5, 3, 4.5, 6, 9, 13, 19):
            d = (marker + distance) * unit
            for rank, angle in enumerate(angles):  # the name just touches a circle of radius d around its point
                c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
                beside = (d + w / 2) / max(abs(c), 1e-9)
                above = (d + h / 2) / max(abs(s), 1e-9)
                middle = (abs(c) * w + abs(s) * h) / 2
                corner = middle + math.sqrt(max(0.0, middle ** 2 - (w * w + h * h) / 4 + d * d))
                t = beside if beside * abs(s) <= h / 2 else above if above * abs(c) <= w / 2 else corner
                x, y = px + t * c - w / 2, py + t * s - h / 2
                near = (across > x - reach) & (across < x + w + reach) & (up > y - reach) & (up < y + h + reach)
                inside = x > frame.x0 and y > frame.y0 and x + w < frame.x1 and y + h < frame.y1
                if inside and not near.any():
                    yield distance + 0.12 * rank, (x, y, x + w, y + h), distance > 6

    def apart(first, second, pad=0.8 * unit):
        return first[2] + pad < second[0] or second[2] + pad < first[0] or first[3] + pad < second[1] \
            or second[3] + pad < first[1]

    def wire(name, box):
        """The pointer from a name to its point, as a row of small boxes."""
        start, end = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2]), np.array(place(points[name]))
        steps = [start + (end - start) * t for t in np.linspace(0, 1, 25)]
        return [(x, y, x, y) for x, y in steps if apart((x, y, x, y), box, 0)]

    def free(name, box, joined):
        if any(not apart(box, b) for b in taken + wires):
            return False
        others = marks[np.hypot(*(marks[:, :2] - place(points[name])).T) > 0.5 * unit] if joined else ()
        return all(apart(step, b) for step in (wire(name, box) if joined else ()) for b in taken) and all(
            np.hypot(*(others[:, :2] - step[:2]).T).min(initial=np.inf) > (marker + 0.5) * unit
            for step in (wire(name, box) if joined else ()))

    options, failed, wires = {name: sorted(choices(name)) for name in points}, [], []
    for name in sorted(points, key=lambda n: len(options[n])):  # the most crowded name chooses first
        found = next((c for c in options[name] if free(name, *c[1:])), None)
        if found is None:
            failed.append(name)
            continue
        _, box, joined = found
        taken.append(box)
        wires += wire(name, box) if joined else []
        px, py = place(points[name])
        dx, dy = ((box[0] + box[2]) / 2 - px) / unit, ((box[1] + box[3]) / 2 - py) / unit
        arrow = dict(arrowstyle="-", color=MUTED, lw=0.4, shrinkA=0, shrinkB=marker) if joined else None
        ax.annotate(name, points[name], xytext=(dx, dy), textcoords="offset points", ha="center", va="center",
                    fontsize=size, arrowprops=arrow, zorder=7)
    return failed


# ---------------------------------------------------------------- what a reader would see
def luminance(rgb):
    """Relative luminance of a colour given as three values from 0 to 1 (WCAG)."""
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first, second):
    """Contrast ratio of two colours, from 1 to 21. Text needs 4.5 and a line or a mark needs 3."""
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def _texts(fig):
    """The visible texts of a figure and the set of those that are tick labels."""
    ticks, unseen = set(), set()
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            low, high = sorted(axis.get_view_interval())
            slack = 1e-9 * (high - low or 1)
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                ticks.update((tick.label1, tick.label2))
                if not ax.axison or not low - slack <= tick.get_loc() <= high + slack:
                    unseen.update((tick.label1, tick.label2))
            if not ax.axison:
                unseen.update((axis.label, axis.offsetText))
    shown = [t for t in fig.findobj(Text) if t not in unseen and t.get_visible() and t.get_text().strip()]
    return shown, ticks


def overflow(fig):
    """How far, in inches, anything reaches beyond each edge of the canvas. Empty when all of it is inside."""
    fig.canvas.draw()
    width, height = fig.get_size_inches()
    box = fig.get_tightbbox(fig.canvas.get_renderer())
    beyond = dict(left=-box.x0, bottom=-box.y0, right=box.x1 - width, top=box.y1 - height)
    return {side: round(float(v), 3) for side, v in beyond.items() if v > 0.005}


def cut_off(ax):
    """How many data points of lines and scatter plots lie beyond the axis limits, where nobody sees them."""
    (x0, x1), (y0, y1) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    dx, dy = 1e-6 * (x1 - x0), 1e-6 * (y1 - y0)
    clipped = [a for a in (*ax.lines, *ax.collections) if a.get_visible() and a.get_clip_on()]
    drawn = [a.get_xydata() for a in clipped if isinstance(a, Line2D) and a.get_transform() == ax.transData]
    drawn += [np.ma.filled(np.ma.asarray(a.get_offsets(), dtype=float), np.nan) for a in clipped
              if isinstance(a, PathCollection) and a.get_offset_transform() == ax.transData]
    points = np.concatenate([np.empty((0, 2)), *(np.asarray(d, dtype=float).reshape(-1, 2) for d in drawn)])
    points = points[np.isfinite(points).all(axis=1)]
    beyond = (points[:, 0] < x0 - dx) | (points[:, 0] > x1 + dx) | (points[:, 1] < y0 - dy) | (points[:, 1] > y1 + dy)
    return int(beyond.sum())


def _widen(mask, by):
    out = np.pad(mask, by)
    base = out.copy()
    for dy in range(-by, by + 1):
        for dx in range(-by, by + 1):
            out |= np.roll(np.roll(base, dy, axis=0), dx, axis=1)
    return out


def collisions(fig, dpi=200):
    """Compare the ink of every text with the rest of the picture.

    The result has three lists: pairs of texts that touch, texts that a line, an edge or a pointer touches, and texts that
    are too pale for the colour behind them. A text with a halo may stand on a line, but not on a pointer."""
    old_dpi = fig.dpi
    fig.set_dpi(dpi)
    try:
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        texts, _ = _texts(fig)

        def alone(draw):
            renderer.clear()
            draw()
            rows, columns = np.nonzero(np.asarray(renderer.buffer_rgba())[..., 3] > 60)
            if not len(rows):
                return None
            box = rows.min(), rows.max() + 1, columns.min(), columns.max() + 1
            return box, (np.asarray(renderer.buffer_rgba())[box[0]:box[1], box[2]:box[3], 3] > 60).copy()

        ink, pointers = {}, []
        for text in texts:
            effects, patch = text.get_path_effects(), text.get_bbox_patch()
            seen = patch.get_visible() if patch else None
            text.set_path_effects([])
            if patch:
                patch.set_visible(False)
            if isinstance(text, Annotation):
                text.update_positions(renderer)
            found = alone(lambda: Text.draw(text, renderer))
            text.set_path_effects(effects)
            if patch:
                patch.set_visible(seen)
            if found:
                ink[text] = found
            if getattr(text, "arrow_patch", None) is not None and text.arrow_patch.get_visible():
                pointers.append((text, alone(lambda: text.arrow_patch.draw(renderer))))

        kept = [(t, t.get_alpha()) for t in texts]
        for text in texts:
            text.set_alpha(0)
        fig.canvas.draw()
        behind = np.asarray(fig.canvas.buffer_rgba())[..., :3].astype(int).copy()
        for text, alpha in kept:
            text.set_alpha(alpha)
    finally:
        fig.set_dpi(old_dpi)

    def meet(first, second, by):
        (a0, a1, b0, b1), mask = first
        (c0, c1, d0, d1), other = second
        if a0 - by >= c1 or c0 >= a1 + by or b0 - by >= d1 or d0 >= b1 + by:
            return False
        wide = np.zeros(behind.shape[:2], dtype=bool)
        wide[c0:c1, d0:d1] = other
        padded = np.pad(wide, by)
        return bool((padded[a0:a1 + 2 * by, b0:b1 + 2 * by] & _widen(mask, by)).any())

    result = {"overlap": [], "crossed": [], "pale": []}
    names = list(ink)
    for i, text in enumerate(names):
        (top, bottom, left, right), mask = ink[text]
        wide = _widen(mask, 2)  # 0.7 pt around the letters, as between two texts
        area = np.pad(behind, ((2, 2), (2, 2), (0, 0)), mode="edge")[top:bottom + 4, left:right + 4][wide]
        ground = np.median(area, axis=0)
        strange = (np.abs(area - ground).max(axis=1) > 25).sum()  # a thin line is faint at this resolution
        pointed = any(owner is not text and found and meet(ink[text], found, 1) for owner, found in pointers)
        if pointed or strange > 3 and not text.get_path_effects():
            result["crossed"].append(text.get_text())
        ratio = contrast(mcolors.to_rgb(text.get_color()), ground / 255)
        if ratio < 4.45:
            result["pale"].append((text.get_text(), round(ratio, 1)))
        for other in names[i + 1:]:
            if meet(ink[text], ink[other], 2):
                result["overlap"].append((text.get_text(), other.get_text()))
    return result


def inspect(fig, facts=None, accept=(), smallest=6.0):
    """All faults that a reader would see, as sentences. `accept` lists texts, or whole sentences of this function, that
    you have looked at and approved."""
    accept, problems = set(accept), []
    for side, beyond in overflow(fig).items():
        problems.append(f"the drawing reaches {beyond} in beyond the {side} edge")
    if hidden := sum(cut_off(ax) for ax in fig.axes):
        problems.append(f"the axis limits cut off {hidden} data point{'s' * (hidden > 1)}")
    found = collisions(fig)
    problems += [f"two texts touch: {a!r} and {b!r}" for a, b in found["overlap"] if not {a, b} & accept]
    problems += [f"something touches the text {t!r}" for t in found["crossed"] if t not in accept]
    problems += [f"the text {t!r} is pale: contrast {r}, needed 4.5" for t, r in found["pale"] if t not in accept]
    texts, ticks = _texts(fig)
    for text in sorted({t.get_text() for t in texts if t.get_fontsize() < smallest - 0.01} - accept):
        problems.append(f"the text {text!r} is smaller than {smallest} pt")
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            if ax.axison and axis.get_offset_text().get_text().strip():
                problems.append("an axis shows a multiplier such as 1e6: change the unit in its label")
    if facts is not None:
        for text in texts:
            typed = [n for n in numbers(text.get_text()) if n not in facts.printed]
            if typed and text not in ticks and text.get_text() not in accept | {"0"}:
                problems.append(f"typed by hand: {', '.join(typed)} in {text.get_text()!r}")
    return [p for p in problems if p not in accept]


def save(fig, name, out, facts=None, accept=(), strict=True, dpi=600, smallest=6.0, formats=("png", "pdf", "svg")):
    """Check the figure and write it at the size it was drawn.

    PNG for viewing, PDF for journals and LaTeX, SVG with outlined letters for Word. The same data give the same files.
    NAME.json keeps the size, the texts and the source of every number. With strict=False faults are reported and the
    files are written all the same."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    problems = inspect(fig, facts, accept, smallest)
    width, height = (round(float(v), 3) for v in fig.get_size_inches())
    box = fig.get_tightbbox(fig.canvas.get_renderer())
    empty = [f"{side} {v:.2f}" for side, v in (("top", height - box.y1), ("bottom", box.y0), ("left", box.x0),
                                               ("right", width - box.x1)) if v > 0.15]
    notes = [f"taller than {TALL} in, so look for a hole in the page"] if height > TALL else []
    notes += [f"empty margin in inches: {', '.join(empty)}"] if empty else []
    print("\n  ".join([f"{name}: {width} x {height} in", *(f"({n})" for n in notes), *(f"- {p}" for p in problems)]))
    if problems and strict:
        plt.close(fig)
        raise FigureError(f"{name}: " + "; ".join(problems) + " (strict=False writes the files for a look)")
    texts, ticks = _texts(fig)
    printed = sorted({t.get_text() for t in texts if t not in ticks})
    undated = {"png": {"Software": None}, "svg": {"Date": None, "Creator": None},
               "pdf": {"CreationDate": None, "Creator": None, "Producer": None}}
    files = {}
    for kind in formats:
        path = out / f"{name}.{kind}"
        fig.savefig(path, dpi=dpi, metadata=undated.get(kind))
        files[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if kind == "pdf" and b"/Type3" in path.read_bytes():
            raise FigureError(f"{path.name} has Type 3 fonts, which many journals refuse")
    plt.close(fig)
    record = {"width_in": width, "height_in": height, "problems": problems, "accepted": sorted(accept),
              "texts": printed, "files": files}
    if facts is not None:
        used = {n for text in printed for n in numbers(text)}
        record["numbers"] = {n: sorted(facts.printed[n]) for n in sorted(used) if n in facts.printed}
    (out / f"{name}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return record


setup()
