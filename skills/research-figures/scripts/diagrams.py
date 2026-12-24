"""Textbook equilibrium diagrams: one curve moves and the market goes from E0 to E1.

The old curve is grey and dashed, the new curve vermillion and the curve that stays black. E0 is an open circle and E1 a
filled one. Curves are functions that give the price for a quantity, so a crossing is computed and never drawn by eye.
"""
from __future__ import annotations

import numpy as np
from matplotlib.patches import Rectangle

import figstyle as fs


def meet(first, second, low, high):
    """The crossing (x, y) of two curves between `low` and `high`. The curves have to cross once in that range."""
    def gap(x):
        return first(x) - second(x)

    left, right = float(low), float(high)
    if gap(left) * gap(right) > 0:
        raise fs.FigureError("the two curves do not cross in this range")
    for _ in range(200):
        middle = (left + right) / 2
        if gap(left) * gap(middle) <= 0:
            right = middle
        else:
            left = middle
    x = (left + right) / 2
    return x, float(first(x))


def textbook(ax, xlim, ylim, xlabel, ylabel):
    """Two axes with arrowheads that start at 0. Only the values that the argument names get a tick."""
    ax.set(xlim=xlim, ylim=ylim, xticks=[], yticks=[])
    ax.plot(1, 0, ">", color=fs.INK, ms=3, transform=ax.transAxes, clip_on=False, zorder=10)
    ax.plot(0, 1, "^", color=fs.INK, ms=3, transform=ax.transAxes, clip_on=False, zorder=10)
    ax.set_xlabel(xlabel, loc="right")
    ax.set_ylabel(ylabel, loc="top")
    ax.tick_params(length=0, pad=2.5)
    if xlim[0] == 0 and ylim[0] == 0:
        ax.annotate("0", (0, 0), xycoords="axes fraction", xytext=(-2.5, -2.5), textcoords="offset points", ha="right",
                    va="top", fontsize=fs.PAGE["size"] - 0.5)


def named(ax, x=(), y=()):
    """Tick labels at named values, for example x=[(q0, "$Q_0$"), (q1, "$Q_1$")]."""
    if x:
        ax.set_xticks([v for v, _ in x], [name for _, name in x])
    if y:
        ax.set_yticks([v for v, _ in y], [name for _, name in y])


def curve(ax, function, low, high, role="same", name=None, at="end", dx=4.0, dy=0.0, points=300):
    """Draw a curve over the part of `low` to `high` that lies inside the panel and name it at one end.

    `role` is "same", "old" or "new". The name of an old curve is grey, the others are black."""
    style = {"same": fs.SAME, "old": fs.OLD, "new": fs.NEW}[role]
    x = np.linspace(low, high, points)
    y = np.array([function(v) for v in x], dtype=float)
    y0, y1 = ax.get_ylim()
    keep = (y >= y0) & (y <= y1)
    ax.plot(x[keep], y[keep], zorder={"old": 2, "same": 3, "new": 4}[role], solid_capstyle="round", **style)
    if name:
        i = -1 if at == "end" else 0
        fs.label(ax, x[keep][i], y[keep][i], name, dx=dx, dy=dy, color=fs.MUTED if role == "old" else fs.INK,
                 fontsize=fs.PAGE["size"])


def guides(ax, x, y):
    """Dashed lines from a point to both axes."""
    x0, y0 = ax.get_xlim()[0], ax.get_ylim()[0]
    ax.plot([x, x], [y0, y], zorder=1, **fs.GUIDE)
    ax.plot([x0, x], [y, y], zorder=1, **fs.GUIDE)


def before(ax, x, y, name=None, dx=5.0, dy=5.0):
    """The equilibrium before the change: an open circle with its guides. name_points() finds a place for its name."""
    guides(ax, x, y)
    ax.plot(x, y, "o", ms=5, mfc="white", mec=fs.INK, mew=0.9, zorder=8)
    if name:
        fs.label(ax, x, y, name, dx=dx, dy=dy, fontsize=fs.PAGE["size"])


def after(ax, x, y, name=None, dx=5.0, dy=5.0):
    """The equilibrium after the change: a filled circle with its guides. name_points() finds a place for its name."""
    guides(ax, x, y)
    ax.plot(x, y, "o", ms=5.2, color=fs.VERMILLION, mec="white", mew=0.5, zorder=9)
    if name:
        fs.label(ax, x, y, name, dx=dx, dy=dy, fontsize=fs.PAGE["size"])


def name_points(ax, points):
    """Name the equilibria where no curve or guide is in the way. `points` maps a name such as "$E_0$" to its (x, y).

    Call it after everything else has been drawn."""
    failed = fs.point_labels(ax, points, fontsize=fs.PAGE["size"])
    if failed:
        raise fs.FigureError(f"no free place for {', '.join(failed)}: make the panel larger or move a curve")


def shift(ax, start, end):
    """The arrow from the old curve to the new one. Give two points at the same height or at the same quantity."""
    ax.annotate("", xy=end, xytext=start, zorder=6,
                arrowprops=dict(arrowstyle="-|>", color=fs.VERMILLION, lw=1.0, mutation_scale=7, shrinkA=2.5, shrinkB=2.5))


def travel(ax, function, start, end):
    """The stretch of the curve that stays put along which the market moved from E0 to E1."""
    x = np.linspace(start, end, 60)
    ax.plot(x, [function(v) for v in x], color=fs.VERMILLION, lw=2.4, solid_capstyle="butt", zorder=5)


def spending(ax, before_, after_, quantity=fs.tint(fs.BLUE, 0.25)):
    """Areas that split the change in spending when the market goes from (q0, p0) to (q1, p1).

    The price effect is the change in price on the smaller quantity. The quantity effect is the change in quantity at the
    old price when purchases fall and at the new price when they rise. The two effects add up to the whole change. Give
    another colour for the quantity effect when blue already has a meaning in the paper."""
    (q0, p0), (q1, p1) = before_, after_
    q, p = min(q0, q1), p0 if q1 < q0 else p1
    for corner, wide, high, colour in (((0, 0), q, min(p0, p1), fs.SHADE),
                                       ((0, min(p0, p1)), q, abs(p1 - p0), fs.tint(fs.VERMILLION, 0.2)),
                                       ((q, 0), abs(q1 - q0), p, quantity)):
        ax.add_patch(Rectangle(corner, wide, high, facecolor=colour, edgecolor="none", zorder=0))
    parts = {"price": (p1 - p0) * q, "quantity": (q1 - q0) * p}
    if abs(sum(parts.values()) - (p1 * q1 - p0 * q0)) > 1e-9 * max(1.0, abs(p0 * q0)):
        raise fs.FigureError("the two effects do not add up to the change in spending")
    return parts
