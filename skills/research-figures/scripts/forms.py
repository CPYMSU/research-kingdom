"""Forms that empirical papers use again and again. Each function draws into a panel made with figstyle.

Only statistics that a reader can check against the figure are computed here: bin means, partial regression and the parts
of a change. Estimation belongs in the analysis, which writes its results to the facts file.
"""
from __future__ import annotations

import numpy as np
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path

import figstyle as fs


def swarm(values, width, height):
    """Sideways positions that keep the points of a strip apart. `width` and `height` are one mark in data units."""
    placed, out = [], np.zeros(len(values))
    for i in np.argsort(values, kind="stable"):
        step = 0
        while True:
            free = [x for x in ({0.0} if step == 0 else {step * width / 2, -step * width / 2})
                    if all(((x - a) / width) ** 2 + ((values[i] - b) / height) ** 2 >= 1 - 1e-9 for a, b in placed)]
            if free:
                out[i] = max(free) if len(placed) % 2 else min(free)
                placed.append((out[i], values[i]))
                break
            step += 1
    return out


def edge_points(ax, x, y, **style):
    """Draw every point. A point beyond the axis limits becomes an open triangle at the edge that it left through.

    Set the limits first. Returns the number of such points, which belongs in the caption."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    (x0, x1), (y0, y1) = sorted(ax.get_xlim()), sorted(ax.get_ylim())
    inside = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    ax.scatter(x[inside], y[inside], **{"s": 9, "color": fs.GREY, "lw": 0, "zorder": 2, **style})
    dx, dy = 0.018 * (x1 - x0), 0.022 * (y1 - y0)
    for a, b in zip(x[~inside], y[~inside]):
        shape = "v" if b < y0 else "^" if b > y1 else "<" if a < x0 else ">"
        ax.scatter([min(max(a, x0 + dx), x1 - dx)], [min(max(b, y0 + dy), y1 - dy)], s=13, marker=shape,
                   facecolor="white", edgecolor=fs.MUTED, linewidths=0.7, zorder=3)
    return int((~inside).sum())


def bins(x, y, count):
    """Means of x and y in groups of nearly equal size, in the order of x."""
    order = np.argsort(x, kind="stable")
    groups = np.array_split(order, count)
    return np.array([np.mean(np.asarray(x)[g]) for g in groups]), np.array([np.mean(np.asarray(y)[g]) for g in groups])


def partial(y, x, others=None):
    """Take the other regressors and the constant out of x and y.

    Returns both residuals and the slope between them, which equals the coefficient of x in the full regression."""
    y, x = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    rest = np.ones((len(y), 1)) if others is None else np.column_stack([np.ones(len(y)), others])
    x_left = x - rest @ np.linalg.lstsq(rest, x, rcond=None)[0]
    y_left = y - rest @ np.linalg.lstsq(rest, y, rcond=None)[0]
    return x_left, y_left, float(x_left @ y_left / (x_left @ x_left))


def forest(ax, rows, colour=fs.INK):
    """Estimates with their intervals, one row each.

    A row is {"group": "Sample"} or {"label", "est", "ci": (low, high), "kind"}, with a narrower "inner" interval if you
    have one. The kinds are "main" (diamond), "check" (filled circle) and "later" (open circle, for a check that was
    added after seeing the data). Returns the height of every estimate."""
    y, heights, names = 0.0, [], []
    for r in rows:
        if "group" in r:
            y += 0.35 if heights else 0
            names.append((y, r["group"], True))
        else:
            later = r.get("kind") == "later"
            shade = fs.MUTED if later else colour
            ax.plot(r["ci"], [y, y], color=shade, lw=0.9, solid_capstyle="butt", zorder=2)
            if "inner" in r:
                ax.plot(r["inner"], [y, y], color=shade, lw=2.2, solid_capstyle="butt", zorder=2)
            main = r.get("kind") == "main"
            ax.plot(r["est"], y, "D" if main else "o", ms=5.2 if main else 4.4, mfc="white" if later else shade,
                    mec=shade if later else "white", mew=0.9 if later else 0.6, zorder=3)
            names.append((y, r["label"], False))
            heights.append(y)
        y += 1
    ax.set_ylim(y - 0.4, -0.6)
    ax.set_yticks([])
    fs.bare(ax, bottom=True)
    for height, name, group in names:
        ax.annotate(name, (0, height), xycoords=("axes fraction", "data"), xytext=(-6, 0), textcoords="offset points",
                    ha="right", va="center", fontweight="bold" if group else "normal", annotation_clip=False)
    return heights


def before_after(ax, rows):
    """A line for each unit from its old value (open circle) to its new value (filled circle).

    A row is (name, old, new, colour)."""
    for y, (name, old, new, colour) in enumerate(rows):
        ax.plot([old, new], [y, y], color=fs.GREY, lw=1.1, zorder=1, solid_capstyle="butt")
        ax.plot(old, y, "o", ms=5.4, mfc="white", mec=colour, mew=0.9, zorder=3)
        ax.plot(new, y, "o", ms=3.8, color=colour, mew=0, zorder=4)  # inside the open circle when nothing changed
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    fs.bare(ax, bottom=True)


def bridge(ax, start, changes, end, colours=None, digits=1, tolerance=1e-6):
    """From one total to another through its parts. `start`, `end` and each of the `changes` are (name, value).

    The parts have to add up. So do the printed numbers, because a reader will add them."""
    names, values = zip(start, *changes, end)
    if abs(sum(values[:-1]) - values[-1]) > tolerance:
        raise fs.FigureError(f"the parts lead to {sum(values[:-1])}, not to {values[-1]}: show the difference as a part")
    shown = [float(fs.num(v, digits).replace(",", "").replace(fs.MINUS, "-")) for v in values]
    if abs(sum(shown[:-1]) - shown[-1]) > 1e-9:
        raise fs.FigureError(f"the rounded parts lead to {sum(shown[:-1]):g}, not to {shown[-1]:g}: print another decimal")
    level = start[1]
    ax.bar(0, start[1], width=0.62, color=fs.MUTED)
    fs.label(ax, 0, start[1], fs.num(start[1], digits), dy=2)
    for i, (_, change) in enumerate(changes, 1):
        shade = (colours or {}).get(names[i], fs.BLUE if change > 0 else fs.VERMILLION)
        ax.plot([i - 0.69, i + 0.31], [level, level], color=fs.INK, lw=0.6)
        ax.bar(i, change, bottom=level, width=0.62, color=shade)
        level += change
        fs.label(ax, i, max(level, level - change), fs.num(change, digits, signed=True), dy=2)
    last = len(changes) + 1
    ax.plot([last - 0.69, last - 0.31], [level, level], color=fs.INK, lw=0.6)
    ax.bar(last, end[1], width=0.62, color=fs.INK)
    fs.label(ax, last, end[1], fs.num(end[1], digits), dy=2)
    ax.set_xlim(-0.5, last + 0.5)
    ax.set_xticks(range(last + 1), names)
    ax.tick_params(axis="x", length=0)


def flows(ax, table, left, right, colours, total=None, digits=0, space=0.07, bar=0.03):
    """Bands from the groups on the left to the groups on the right, each as thick as its value (a Sankey diagram).

    table[i][j] is the flow from left[i] to right[j], and each group on the left has a colour. Panels that are compared
    need the same `total`, so that equal bands mean equal amounts. Join small groups, because about ten names is the
    most that a reader can follow."""
    table = np.asarray(table, dtype=float)
    scale = (1 - space * (max(table.shape) - 1)) / (total or table.sum())
    ends = []
    for side, (names, sums) in enumerate(((left, table.sum(axis=1)), (right, table.sum(axis=0)))):
        tops = 1 - np.concatenate([[0], np.cumsum(sums * scale + space)[:-1]])
        ends.append(tops.copy())
        middle = (tops - sums * scale / 2) * ax.bbox.height * 72 / ax.figure.dpi  # in points
        places = -np.array(fs.spread(list(-middle), 1.4 * fs.PAGE["size"]))
        shades = [fs.INK] * len(sums) if side else colours
        for top, value, name, old, new, shade in zip(tops, sums, names, middle, places, shades):
            high = value * scale
            ax.add_patch(Rectangle((side * (1 - bar), top - high), bar, high, color=shade, lw=0, zorder=3))
            fs.label(ax, side, top - high / 2, f"{name} {fs.num(value, digits)}", dx=5 if side else -5, dy=0)
            ax.texts[-1].xyann = (5 if side else -5, new - old)
    for i, shade in enumerate(colours):
        for j in range(table.shape[1]):
            if table[i, j] > 0:
                (a, b), high = (ends[0][i], ends[1][j]), table[i, j] * scale
                points = [(bar, a), (0.5, a), (0.5, b), (1 - bar, b), (1 - bar, b - high), (0.5, b - high),
                          (0.5, a - high), (bar, a - high), (bar, a)]
                codes = [Path.MOVETO, *[Path.CURVE4] * 3, Path.LINETO, *[Path.CURVE4] * 3, Path.CLOSEPOLY]
                ax.add_patch(PathPatch(Path(points, codes), facecolor=fs.tint(shade, 0.45), edgecolor="white", lw=0.4))
                ends[0][i] -= high
                ends[1][j] -= high
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")


def states(ax, grid, names, columns, colours=(fs.SKY, "#dedede", "#4a4a4a"), breaks=()):
    """A row for each unit and a cell for each period. The states are -1, 0 and 1. A missing value stays an empty frame.

    `columns` maps the number of a column, counted from 0, to its label. `breaks` lists the columns before which a gap
    opens, for example at each new year. Returns the left edge of every column."""
    grid = np.asarray(grid, dtype=float)
    left = [j + 0.5 * sum(b <= j for b in breaks) for j in range(grid.shape[1])]
    for i, line in enumerate(grid):
        for x, value in zip(left, line):
            missing = np.isnan(value)
            ax.add_patch(Rectangle((x + 0.05, i + 0.06), 0.9, 0.88, lw=0.4 if missing else 0, edgecolor=fs.GREY,
                                   facecolor="white" if missing else colours[int(np.sign(value)) + 1]))
    ax.set(xlim=(0, left[-1] + 1), ylim=(len(grid), 0))
    ax.set_xticks([left[j] + 0.5 for j in columns], list(columns.values()))
    ax.set_yticks(np.arange(len(grid)) + 0.5, names)
    fs.bare(ax)
    return left
