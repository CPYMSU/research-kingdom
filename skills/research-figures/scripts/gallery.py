"""The complete figure set of a fictional paper, drawn from invented data. Copy the function that fits your question.

The invented story: a landslide closes Harrow Pass for eight months, and the towns beyond it lose their cheap flour. The
eight figures follow the argument: what happened, who supplied whom, who was affected, how the market works, a comparison
without a model, the estimate beside the model, whether it holds and which explanation fits. The ninth, on how the change
spread over many goods, is for the appendix.

    python gallery.py OUT                  # all figures, facts.json and captions.md
    python gallery.py OUT --only 4 A1      # some of them
    python gallery.py OUT --sheet          # also one overview picture

The script keeps three steps apart. invent_data() stands for a data set, analyse() writes every number to facts.json, and
the figures and captions take their numbers from that file.
"""
from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diagrams as dg  # noqa: E402
import figstyle as fs  # noqa: E402
import forms  # noqa: E402

PASS, MILLS, BARGES = fs.VERMILLION, fs.BLUE, fs.GREEN  # one meaning in every figure, and other towns are grey
RANGE = fs.tint(fs.INK, 0.13)  # the range of the model
FIRST, LAST = 13, 20  # the months of the closure
TOWNS = [a + b for b in ("mere", "wick", "stead", "holt", "fold", "gate")
         for a in ("Ald", "Bren", "Cor", "Dun", "Esk", "Fen", "Gar", "Hol")]
GOODS = ["Flour", "Salt", "Rice", "Dried beans", "Sugar", "Lamp oil",  # these came over the pass
         "Milk", "Eggs", "Potatoes", "Firewood", "Wool", "Bricks"]
CARRIED = 6
MODEL = dict(demand=0.35, supply_low=0.65, supply_high=1.25)  # assumed elasticities
ROUTES = {"pass": "over the pass", "mills": "local mills", "barges": "river barges"}
DIAGRAM = dict(lost=0.4, supply=0.9, steep=0.35, flat=1.8)  # assumed values of the two market diagrams
EXPLANATIONS = {"supply lost": (1, -1, 1, 0), "panic buying": (1, 1, 1, 0), "dearer everywhere": (0, 0, 0, 0)}
OUTCOMES = {"price": "Price of flour", "bought": "Flour bought", "milled": "Output of local mills",
            "early": "Price before the closure"}


# ---------------------------------------------------------------- the data and the analysis
def invent_data(seed=191):
    """48 towns and 24 months. Everything here is made up."""
    rng = np.random.default_rng(seed)
    share = np.concatenate([rng.uniform(0.0, 0.18, 15), rng.uniform(0.18, 0.48, 17), rng.uniform(0.51, 0.78, 16)])
    rng.shuffle(share)
    lost = -np.log1p(-share)  # the loss of supply in log points
    distance = 6 + 16 * share + rng.normal(0, 4, 48)
    people = np.exp(rng.normal(8.8 - 1.5 * share, 0.6))
    month = np.arange(1, 25)
    closed = np.where((month >= FIRST) & (month <= LAST), 1.0, 0.0)
    closed[FIRST - 1] = 0.65
    closed[LAST:] = 0.55, 0.25, 0.12, 0.05
    effect = 0.76 * lost + 0.004 * (distance - distance.mean()) + rng.normal(0, 0.13, 48)
    price = np.outer(effect, closed) + 0.03 * np.sin(2 * np.pi * (month - 2) / 12) + rng.normal(0, 0.045, (48, 24))
    goods = rng.normal(0, 0.05, (12, 24))
    goods[:CARRIED] += np.outer(rng.uniform(0.17, 0.34, CARRIED), closed)
    goods[CARRIED + 2, 4:7] = np.nan  # potatoes were not sold in these months
    return dict(share=share, lost=lost, distance=distance, people=people, month=month, log_price=price, goods=goods,
                crowns=np.exp(rng.normal(np.log(21), 0.09, 48)),
                bought=-MODEL["demand"] * effect + rng.normal(0, 0.10, 48), milled=0.5 * effect + rng.normal(0, 0.15, 48),
                to_reliant={"before": (0.66, 0.17, 0.30), "during": (0.0, 0.28, 0.52)},  # share of each route
                sacks={"pass": 41 * (1 - np.minimum(1, 1.02 * closed)) + rng.normal(0, 1.1, 24) * (closed < 0.9),
                       "mills": 47 + 13 * closed + rng.normal(0, 1.0, 24),
                       "barges": 12 + 7.5 * np.convolve(closed, [0.5, 0.5])[:24] + rng.normal(0, 0.6, 24)})


def full_months(data):
    return (data["month"] > FIRST) & (data["month"] <= LAST)


def log_change(data, months=None):
    """The change in the log price of each town from the mean of the first year."""
    months = full_months(data) if months is None else months
    return data["log_price"][:, months].mean(axis=1) - data["log_price"][:, :12].mean(axis=1)


def goods_states(data, threshold=10):
    """1 where a good was dearer by the threshold or more than in the first year, -1 where it was cheaper, else 0."""
    percent = 100 * np.expm1(data["goods"] - np.nanmean(data["goods"][:, :12], axis=1, keepdims=True))
    return np.where(np.isnan(percent), np.nan, np.sign(percent) * (np.abs(percent) >= threshold))


def fit(y, x, others=None, weights=None):
    """Least squares with standard errors that allow for unequal variances (HC1): the slope of x and its interval."""
    root = np.ones(len(y)) if weights is None else np.sqrt(weights / np.mean(weights))
    design = np.column_stack([x, np.ones(len(y))] + ([] if others is None else [others])) * root[:, None]
    inverse = np.linalg.inv(design.T @ design)
    beta = inverse @ design.T @ (y * root)
    scores = design * (y * root - design @ beta)[:, None]
    scale = len(y) / (len(y) - design.shape[1])
    error = np.sqrt((inverse @ scores.T @ scores @ inverse)[0, 0] * scale)
    return dict(est=float(beta[0]), low=float(beta[0] - 2.014 * error), high=float(beta[0] + 2.014 * error))


def analyse(data):
    """Every number that a figure or a caption prints, in the unit in which it is printed."""
    share, lost, distance, people = (data[k] for k in ("share", "lost", "distance", "people"))
    change, reliant = log_change(data), share >= 0.5
    index = 100 * np.exp(data["log_price"] - data["log_price"][:, :12].mean(axis=1, keepdims=True))
    peak = int(np.argmax(index[reliant].mean(axis=0)))
    before = {k: float(v[:12].mean()) for k, v in data["sacks"].items()}
    during = {k: float(v[full_months(data)].mean()) for k, v in data["sacks"].items()}
    moved = {k: during[k] - before[k] for k in before}
    flows = {when: [[sacks[k] * part, sacks[k] * (1 - part)] for k, part in zip(ROUTES, data["to_reliant"][when])]
             for when, sacks in (("before", before), ("during", during))}
    largest = people >= np.sort(people)[-5]
    late = log_change(data, (data["month"] > LAST - 4) & (data["month"] <= LAST))
    first_year = data["log_price"][:, 6:12].mean(axis=1) - data["log_price"][:, :6].mean(axis=1)
    slopes = {"price": fit(change, lost, distance), "bought": fit(data["bought"], lost, distance),
              "milled": fit(data["milled"], lost, distance), "early": fit(first_year, lost, distance)}
    signs = [0 if s["low"] < 0 < s["high"] else (1 if s["est"] > 0 else -1) for s in slopes.values()]
    thirds = [dict(mean=float(np.expm1(change[g]).mean() * 100), low=100 * float(share[g].min()), towns=100 * len(g) / 48,
                   high=100 * float(share[g].max()), people=100 * float(people[g].sum() / people.sum()))
              for g in np.array_split(np.argsort(share), 3)]
    market = {}
    for kind in ("steep", "flat"):  # supply Q = (1 - lost) P^supply meets demand Q = P^(-elasticity)
        price = (1 - DIAGRAM["lost"]) ** (-1 / (DIAGRAM[kind] + DIAGRAM["supply"]))
        quantity = price ** -DIAGRAM[kind]
        market[kind] = dict(elasticity=DIAGRAM[kind], price=100 * price - 100, quantity=100 * quantity - 100,
                            spending=100 * price * quantity - 100)
    states = goods_states(data)[:, full_months(data)]
    groups = {when: [sum(line[g] for line in table) for g in (0, 1)] for when, table in flows.items()}
    groups["lost"] = 100 * (1 - groups["during"][0] / groups["before"][0])
    return dict(
        towns=48, level=95, full_months=int(full_months(data).sum()),
        price=dict(peak=float(index[reliant].mean(axis=0)[peak]) - 100, month=int(data["month"][peak]),
                   others=float(index[~reliant].mean(axis=0)[peak]) - 100),
        sacks=dict(before=sum(before.values()), during=sum(during.values()), change=moved,
                   made_up=-100 * (moved["mills"] + moved["barges"]) / moved["pass"]),
        flows=flows, routes={"before": list(before.values()), "during": list(during.values())},
        groups=groups,
        sample=dict(reliant=int(reliant.sum())), thirds=thirds,
        model=dict(MODEL, low=1 / (MODEL["demand"] + MODEL["supply_high"]),
                   high=1 / (MODEL["demand"] + MODEL["supply_low"])),
        market=dict(market, lost=100 * DIAGRAM["lost"], supply=DIAGRAM["supply"]), slopes=slopes, signs=signs,
        fits={name: sum(a == b for a, b in zip(predicted, signs)) for name, predicted in EXPLANATIONS.items()}, outcomes=4,
        checks=dict(main=slopes["price"], bare=fit(change, lost), weighted=fit(change, lost, distance, people),
                    without=fit(change[~largest], lost[~largest], distance[~largest]), late=fit(late, lost, distance),
                    early=slopes["early"]),
        goods=dict(threshold=10, carried=100 * float((states[:CARRIED] == 1).mean()),
                   local=100 * float((states[CARRIED:] == 1).mean())))


# ---------------------------------------------------------------- the figures
def figure1(d, f, out):
    """What happened? The price in both groups of towns, the flour that arrived, and how the loss was made up."""
    fig = fs.figure(2.38)
    a, b, c = fs.row(fig, 3, bottom=0.42, height=1.62, left=0.36, right=0.06, gap=0.54)
    index = 100 * np.exp(d["log_price"] - d["log_price"][:, :12].mean(axis=1, keepdims=True))
    for ax in (a, b):
        fs.period(ax, FIRST - 0.5, LAST + 0.5, "pass closed")
        ax.set(xlim=(0.5, 24.5), xticks=[1, 6, 12, 18, 24], xlabel="Month")
    a.plot(d["month"], index[d["share"] >= 0.5].mean(axis=0), color=PASS)
    a.plot(d["month"], index[d["share"] < 0.5].mean(axis=0), color=fs.MUTED)
    a.set(ylim=(80, 275), yticks=[100, 150, 200, 250])
    fs.label(a, f["price.month"], 100 + f["price.peak"], f.text("price.peak", 0, True, unit="%"), dy=3, fontweight="bold")
    fs.label(a, 12, 170, "towns that\nrelied on\nthe pass", dx=-1)
    fs.label(a, 17, 100 + f["price.others"], "other towns", dy=4)
    for (route, name), colour, dy in zip(ROUTES.items(), (PASS, MILLS, BARGES), (-8, 6, 6)):
        b.plot(d["month"], d["sacks"][route], color=colour)
        fs.label(b, 1, d["sacks"][route][:7].mean(), name, dx=1, dy=dy)
    b.set(ylim=(0, 82), yticks=[0, 20, 40, 60])
    forms.bridge(c, ("before", f["sacks.before"]), [(k, f["sacks.change"][k]) for k in ("pass", "mills", "barges")],
                 ("closed", f["sacks.during"]), colours={"pass": PASS, "mills": MILLS, "barges": BARGES}, digits=0)
    f.register(0, "sacks.before", "sacks.during", *(f"sacks.change.{k}" for k in ROUTES))
    c.set(ylim=(0, 118), yticks=[0, 50, 100])
    fs.letters(fig, [a, b, c], ["Flour price\n(first year = 100)", "Flour delivered\n(thousand sacks a month)",
                                "How the loss was made up\n(thousand sacks a month)"])
    return fs.save(fig, "fig1_episode", out, f)


def figure2(d, f, out):
    """Who supplied whom? Both panels have the same scale, so equal bands are equal amounts."""
    fig = fs.figure(2.0)
    panels = fs.row(fig, 2, bottom=0.08, height=1.5, left=0.86, right=0.98, gap=1.95)
    for ax, when in zip(panels, ("before", "during")):
        forms.flows(ax, f[f"flows.{when}"], ROUTES.values(), ["towns that relied\non the pass", "other towns"],
                    (PASS, MILLS, BARGES), total=f["sacks.before"])
        f.register(0, *(f"{side}.{when}.{i}" for side, count in (("routes", 3), ("groups", 2)) for i in range(count)))
    fs.letters(fig, panels, ["First year\n(thousand sacks a month)", "Full months of the closure\n(thousand sacks a month)"],
               rise=0.15)
    return fs.save(fig, "fig2_flows", out, f)


def figure3(d, f, out):
    """Who was affected? One dot is one town, and the bars show whether towns and people tell the same story."""
    fig = fs.figure(2.15)
    a, b = fs.row(fig, 2, bottom=0.42, height=1.48, left=0.12, right=0.12, gap=1.15, widths=(1.55, 1.0))
    percent, order, height = 100 * d["share"], np.argsort(d["share"]), {}
    named = [order[24], order[-1]]
    for i in [i for i in order if i not in named] + named:  # a named town lies on top of its column
        cell = int(percent[i] // 5)
        height[cell] = height.get(cell, 0) + 1
        a.plot(5 * cell + 2.5, height[cell], "o", ms=7, color=PASS if percent[i] >= 50 else fs.GREY, mew=0)
        if i in named:
            fs.label(a, 5 * cell + 2.5, height[cell], TOWNS[i], dx=-3, dy=5, ha="left")
    a.axvline(50, color=fs.MUTED, lw=0.6, ls=(0, (2.4, 1.8)))
    top = max(height.values()) + 0.6
    a.set(xlim=(0, 82), ylim=(0.3, top), xticks=[0, 20, 40, 60, 80], yticks=[],
          xlabel="Share of flour that came over the pass in the first year (%)")
    fs.label(a, 50, top, f.text("sample.reliant", 0) + " towns relied on\nthe pass for half or more", dx=5, va="top")
    fs.bare(a, bottom=True)
    for y in range(3):
        for shift, group, colour in ((-0.18, "towns", fs.GREY), (0.18, "people", fs.INK)):
            value = f[f"thirds.{y}.{group}"]
            b.barh(y + shift, value, height=0.32, color=colour)
            fs.label(b, value, y + shift, f.text(f"thirds.{y}.{group}", 0), dx=3)
    b.set(xlim=(0, 62), ylim=(2.5, -0.95), xticks=[0, 20, 40, 60], xlabel="Share of all towns or all people (%)")
    b.set_yticks(range(3), ["lowest third", "middle third", "highest third"])
    fs.key(b, [(dict(marker="s", ms=5.5, color=fs.GREY), "towns"), (dict(marker="s", ms=5.5, color=fs.INK), "people")],
           y=1, dx=3, dy=-5)
    fs.bare(b, bottom=True)
    fs.letters(fig, [a, b], ["Each dot is one town", "Towns and people, by reliance on the pass"])
    return fs.save(fig, "fig3_sample", out, f)


def figure4(d, f, out):
    """How does the market work? The same loss of supply under steep and under flat demand, drawn to scale."""
    fig = fs.figure(2.65)
    panels = fs.row(fig, 2, bottom=0.40, height=1.82, left=0.42, right=0.14, gap=0.62)
    lost, supply = DIAGRAM["lost"], DIAGRAM["supply"]
    for ax, kind in zip(panels, ("steep", "flat")):
        dg.textbook(ax, (0, 1.75), (0, 2.05), "Flour, $Q$", "Price, $P$")
        demand = lambda q, e=DIAGRAM[kind]: q ** (-1 / e)  # noqa: E731
        old = lambda q: q ** (1 / supply)  # noqa: E731
        new = lambda q: (q / (1 - lost)) ** (1 / supply)  # noqa: E731
        q0, p0 = dg.meet(demand, old, 0.2, 1.7)
        q1, p1 = dg.meet(demand, new, 0.2, 1.7)
        parts = dg.spending(ax, (q0, p0), (q1, p1), quantity=fs.LIGHT)
        changes = dict(price=p1 / p0 - 1, quantity=q1 / q0 - 1, spending=sum(parts.values()) / (p0 * q0))
        for name, drawn in changes.items():
            if abs(100 * drawn - f[f"market.{kind}.{name}"]) > 1e-6:
                raise fs.FigureError(f"the diagram does not show the calculated change in {name}")
        dg.curve(ax, old, 0.12, 1.64, "old", "$S_0$")
        dg.curve(ax, new, 0.07, 1.08, "new", "$S_1$")
        dg.curve(ax, demand, 0.3, 1.62, "same", "$D$")
        dg.travel(ax, demand, q1, q0)
        dg.shift(ax, (1.68 ** supply, 1.68), ((1 - lost) * 1.68 ** supply, 1.68))
        dg.before(ax, q0, p0)
        dg.after(ax, q1, p1)
        dg.named(ax, x=[(q1, "$Q_1$"), (q0, "$Q_0$")], y=[(p0, "$P_0$"), (p1, "$P_1$")])
        fs.label(ax, 0, (p0 + p1) / 2, "price effect", dx=4)
        fs.label(ax, q0, 0.17, "quantity effect", dx=4)
        fs.label(ax, 0, 0.86, "unchanged", dx=4)
        dg.name_points(ax, {"$E_0$": (q0, p0), "$E_1$": (q1, p1)})
    changes = [", ".join(f"{name} {f.text(f'market.{kind}.{name}', 0, True, unit='%')}"
                         for name in ("price", "quantity", "spending")) for kind in ("steep", "flat")]
    fs.letters(fig, panels, [f"Steep demand: spending rises\n{changes[0]}", f"Flat demand: spending falls\n{changes[1]}"])
    return fs.save(fig, "fig4_market", out, f)


def figure5(d, f, out):
    """What do the data say without a model? Every town by its reliance, and named towns in crowns per sack."""
    fig = fs.figure(2.5)
    a, b = fs.row(fig, 2, bottom=0.42, height=1.83, left=0.5, right=0.12, gap=1.15, widths=(1.35, 1.0))
    change, order = log_change(d), np.argsort(d["share"])
    for k, group in enumerate(np.array_split(order, 3)):
        a.plot(k + forms.swarm(change[group], 0.105, 0.062), change[group], "o", ms=4.2, mew=0,
               color=fs.tint(PASS, 0.55) if k == 2 else fs.GREY, zorder=2)
        mean = np.log1p(f[f"thirds.{k}.mean"] / 100)
        a.plot([k - 0.3, k + 0.3], [mean, mean], color=fs.INK, lw=1.6, zorder=3, solid_capstyle="butt")
        fs.label(a, k + 0.32, mean, f.text(f"thirds.{k}.mean", 0, True, unit="%"), dx=2, fontweight="bold")
    fs.zero_line(a)
    fs.percent_axis(a, [-20, 0, 25, 50, 100, 200])
    a.set(xlim=(-0.45, 2.75), ylim=(np.log(0.72), np.log(3.8)), ylabel="Change in the price of flour (%)")
    a.set_xticks(range(3), [f"{name}\n({f.text(f'thirds.{k}.low', 0)}–{f.text(f'thirds.{k}.high', 0)}%)"
                            for k, name in enumerate(("lowest third", "middle third", "highest third"))])
    a.tick_params(axis="x", length=0)
    chosen = order[[1, 12, 20, 27, 34, 41, 47]][::-1]
    forms.before_after(b, [(TOWNS[i], d["crowns"][i], d["crowns"][i] * np.exp(change[i]),
                            PASS if d["share"][i] >= 0.5 else fs.MUTED) for i in chosen])
    b.set(xlim=(12, 92), ylim=(6.5, -0.95), xticks=[20, 40, 60, 80], xlabel="Crowns per sack")
    top = chosen[0]
    fs.label(b, d["crowns"][top], 0, "first year", dy=5)
    fs.label(b, d["crowns"][top] * np.exp(change[top]), 0, "closed", dy=5)
    fs.letters(fig, [a, b], ["Every town, by reliance on the pass", "Seven named towns"])
    return fs.save(fig, "fig5_groups", out, f)


def figure6(d, f, out):
    """How large is the effect, and is it the size that the model predicts?"""
    fig = fs.figure(2.5)
    a, b = fs.row(fig, 2, bottom=0.42, height=1.83, left=0.5, right=0.12, gap=0.95, widths=(2.0, 1.0))
    x, y, slope = forms.partial(log_change(d), d["lost"], d["distance"])
    if abs(slope - f["slopes.price.est"]) > 1e-9:
        raise fs.FigureError("the line in the figure is not the estimate in the text")
    x, y = x + d["lost"].mean(), y + log_change(d).mean()  # back to the level that a reader knows
    wide = np.array([0.0, 1.04 * x.max()])
    a.fill_between(wide, f["model.low"] * wide, f["model.high"] * wide, color=RANGE, lw=0, zorder=0)
    a.set(xlim=wide, ylim=(np.log(0.68), np.log(4.4)), xlabel="Supply lost (%)", ylabel="Change in the price of flour (%)")
    fs.percent_axis(a, [-20, 0, 50, 100, 200])
    a.set_xticks([-np.log1p(-s / 100) for s in (0, 25, 50, 75)], ["0", "25", "50", "75"])
    reliant = d["share"] >= 0.5
    forms.edge_points(a, x[~reliant], y[~reliant])
    forms.edge_points(a, x[reliant], y[reliant], color=fs.tint(PASS, 0.55))
    a.plot(*forms.bins(x, y, 12), "o", ms=5, color=fs.INK, mec="white", mew=0.6, zorder=4)
    a.plot(wide, log_change(d).mean() + slope * (wide - d["lost"].mean()), color=fs.INK, lw=1.1, zorder=3)
    fs.key(a, [(dict(marker="o", ms=3.4, mew=0, color=fs.tint(PASS, 0.55)), "a town that relied on the pass"),
               (dict(marker="o", ms=3.4, mew=0, color=fs.GREY), "another town"),
               (dict(marker="o", ms=5, color=fs.INK, mec="white", mew=0.6), "mean of four towns"),
               (dict(marker="s", ms=6, mew=0, color=RANGE), "range of the model")], dx=8, dy=-6, column=True)
    main = f["slopes.price"]
    b.plot([main["low"], main["high"]], [1, 1], color=fs.INK, lw=1.1, solid_capstyle="butt")
    b.plot(main["est"], 1, "D", ms=5.2, color=fs.INK, mec="white", mew=0.6)
    fs.label(b, main["est"], 1, f.text("slopes.price.est", 2), dy=5, fontweight="bold")
    b.barh(0, f["model.high"] - f["model.low"], left=f["model.low"], height=0.36, color=RANGE)
    fs.label(b, f["model.low"], 0, f.text("model.low", 2), dx=-3)
    fs.label(b, f["model.high"], 0, f.text("model.high", 2), dx=3)
    b.set(xlim=(0.35, 1.25), ylim=(-0.6, 1.6), xticks=[0.5, 0.75, 1.0], xlabel="Slope")
    b.set_yticks([0, 1], ["model", "estimate"])
    fs.bare(b, bottom=True)
    fs.letters(fig, [a, b], ["The towns, the estimate and the model", "The two slopes"])
    return fs.save(fig, "fig6_estimate", out, f)


def figure7(d, f, out):
    """Does the result hold? Every check on one scale, with the later one drawn open."""
    fig = fs.figure(2.32, width=0.7 * fs.PAGE["width"])
    ax = fs.axes_at(fig, 1.78, 0.42, 2.65, 1.72)

    def row(name, check, kind):
        found = f[f"checks.{check}"]
        return dict(label=name, kind=kind, est=found["est"], ci=(found["low"], found["high"]))

    ax.axvspan(f["model.low"], f["model.high"], color=RANGE, lw=0, zorder=0)
    fs.zero_line(ax, axis="x")
    heights = forms.forest(ax, [
        row("Main result", "main", "main"),
        {"group": "The same months, other choices"},
        row("Without the distance", "bare", "check"), row("Towns weighted by people", "weighted", "check"),
        row("Without the five largest towns", "without", "check"), row("Last four months only (added later)", "late", "later"),
        {"group": "Months without a closure"},
        row("First year, second half against first", "early", "check")])
    ax.set(xlim=(-0.35, 1.3), xticks=[0, 0.5, 1.0], xlabel="Slope of the price on the loss of supply")
    ax.xaxis.set_major_formatter(lambda v, _: fs.num(v, 1) if v else "0")
    fs.label(ax, f["model.high"], heights[0], f.text("checks.main.est", 2), dx=4, fontweight="bold")
    ax.annotate("range of the model", ((f["model.low"] + f["model.high"]) / 2, 1), xycoords=("data", "axes fraction"),
                xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=7, color=fs.MUTED)
    return fs.save(fig, "fig7_checks", out, f)


def figure8(d, f, out):
    """Which explanation fits? The signs that each one predicts, beside what was measured."""
    fig = fs.figure(2.32)
    a = fs.axes_at(fig, 1.16, 0.52, 2.3, 1.32)
    b = fs.axes_at(fig, 3.85, 0.52, 2.55, 1.32)
    for y, outcome in enumerate(OUTCOMES):
        s = f[f"slopes.{outcome}"]
        a.plot([s["low"], s["high"]], [y, y], color=fs.INK, lw=1.1, solid_capstyle="butt")
        a.plot(s["est"], y, "o", ms=4.8, color=fs.INK, mec="white", mew=0.5)
    fs.zero_line(a, axis="x")
    a.set(xlim=(-0.6, 1.1), ylim=(3.5, -0.5), xticks=[-0.5, 0, 0.5, 1.0], xlabel="Slope on the loss of supply")
    a.xaxis.set_major_formatter(lambda v, _: fs.num(v, 1) if v else "0")
    a.set_yticks(range(4), OUTCOMES.values())
    fs.bare(a, bottom=True)
    for x, (name, predicted) in enumerate(EXPLANATIONS.items()):
        for y, sign in enumerate(predicted):
            agrees = sign == f["signs"][y]
            b.plot(x, y, {1: "^", -1: "v", 0: "_"}[sign], ms=6.5, mew=1.5 if sign == 0 else 0.9,
                   mfc=fs.INK if agrees else "white", mec=fs.INK if agrees else fs.GREY)
        fs.label(b, x, -0.5, name, dy=2)
        fs.label(b, x, 3.5, f"{f.text(f'fits.{name}', 0)} of {f.text('outcomes', 0)}", dy=-3,
                 fontweight="bold" if f[f"fits.{name}"] == 4 else "normal")
    b.set(xlim=(-0.5, 2.5), ylim=(3.5, -0.5), xticks=[], yticks=[])
    fs.bare(b)
    fs.key(b, [(dict(marker="^", ms=5.5, color=fs.INK), "sign as measured"),
               (dict(marker="^", ms=5.5, mfc="white", mec=fs.GREY), "another sign"),
               (dict(marker="_", ms=5.5, mew=1.5, color=fs.INK), "no change")], y=0, dx=6, dy=-27)
    fs.letters(fig, [a, b], ["Measured", "Predicted by three explanations"], rise=0.26)
    return fs.save(fig, "fig8_explanations", out, f)


def figureA1(d, f, out):
    """How did the change spread? The state of twelve goods in every month."""
    fig = fs.figure(2.62)
    ax = fs.axes_at(fig, 0.72, 0.48, 5.12, 1.92)
    left = forms.states(ax, goods_states(d, f["goods.threshold"]), GOODS,
                        {j: str(j + 1) for j in (0, 5, 11, 12, 19, 23)}, breaks=(12,))
    start, end = left[FIRST - 1], left[LAST - 1] + 1
    ax.plot([start, end], [-0.35, -0.35], color=fs.INK, lw=1.0, clip_on=False, solid_capstyle="butt")
    fs.label(ax, (start + end) / 2, -0.35, "pass closed", dy=2)
    ax.plot([0, left[-1] + 1], [CARRIED, CARRIED], color="white", lw=3)
    for height, name in ((CARRIED / 2, "came over\nthe pass"), (1.5 * CARRIED, "local")):
        fs.label(ax, left[-1] + 1, height, name, dx=5)
    limit = f.text("goods.threshold", 0)
    fs.key(ax, [(dict(marker="s", ms=6, mew=0, color="#4a4a4a"), f"dearer by {limit}% or more"),
                (dict(marker="s", ms=6, mew=0, color="#dedede"), "little change"),
                (dict(marker="s", ms=6, mew=0, color=fs.SKY), f"cheaper by {limit}% or more"),
                (dict(marker="s", ms=5.5, mfc="white", mec=fs.GREY, mew=0.6), "not sold")], y=0, dx=5, dy=-24)
    fs.label(ax, 0, 12, "month", dx=-4, dy=-4)
    return fs.save(fig, "figA1_goods", out, f)


FIGURES = {"1": figure1, "2": figure2, "3": figure3, "4": figure4, "5": figure5, "6": figure6, "7": figure7, "8": figure8,
           "A1": figureA1}

# ---------------------------------------------------------------- captions and alternative texts, filled from the facts
CAPTIONS = {
    "1": ("fig1_episode",
        "Flour became dearer in the towns that had relied on the pass. The mills and the barges made up {sacks.made_up:0}% of "
        "the loss. (a) Mean price in towns that had bought half or more of their flour over the pass (vermillion) and in the "
        "other towns (grey). In month {price.month:0} these prices were {price.peak:0}% and {price.others:0}% above the first "
        "year. (b) Flour delivered by each route. (c) The average month of the first year, the change in each route, and the "
        "average of the {full_months:0} full months of the closure. Shading marks the closure. Invented data.",
        "Three panels. The price in reliant towns more than doubles while the pass is closed and then returns. Deliveries over "
        "the pass fall to nothing while mills and barges deliver more. The total stays below its old level."),
    "2": ("fig2_flows",
        "The towns that had relied on the pass lost {groups.lost:0}% of their flour, although mills and barges sent them more. "
        "Bands show the flour that went from each route to each group of towns in an average month (a) of the first year and "
        "(b) of the full months of the closure. Both panels have the same scale. Invented data.",
        "Two flow diagrams. The band from the pass to the reliant towns is the widest before the closure and disappears during "
        "it, while the bands from mills and barges to these towns grow."),
    "3": ("fig3_sample",
        "A third of the towns relied on the pass, and they held a smaller share of the people. (a) Each dot is one of "
        "{towns:0} towns. Vermillion marks the towns that had bought half or more of their flour over the pass. The named "
        "towns are the middle one and the highest one. (b) The share of all towns (grey) and of all people (black) in three "
        "groups of equal size, ordered by reliance. Invented data.",
        "A dot plot of 48 towns by the share of flour that came over the pass, and bars of the share of towns and people in "
        "three groups."),
    "4": ("fig4_market",
        "A loss of supply raises what buyers spend when they cannot easily do without flour, and lowers it when they can. "
        "Supply moves from $S_0$ to $S_1$ and the market moves along demand $D$ from $E_0$ to $E_1$. The areas split the "
        "change in spending into a price effect and a quantity effect. The diagrams are drawn to scale for assumed values: a "
        "loss of {market.lost:0}% of supply, a supply elasticity of {market.supply:1}, and a demand elasticity of "
        "{market.steep.elasticity:2} in (a) and {market.flat.elasticity:2} in (b).",
        "Two supply and demand diagrams. The same shift of supply gives a large price increase under steep demand and a large "
        "fall in quantity under flat demand."),
    "5": ("fig5_groups",
        "The more a town had relied on the pass, the dearer its flour became. (a) Change in the price from the first year to "
        "the full months of the closure, on a logarithmic scale. Each dot is a town and each black line is the mean of its "
        "group. The ranges under the axis give the share of flour that had come over the pass. (b) Both prices in seven "
        "towns, chosen at even steps in the order of reliance. Vermillion marks towns that had relied on the pass. Invented "
        "data.",
        "Dots of 48 towns in three groups, with higher price increases in more reliant groups, and seven towns with their two "
        "prices joined by lines."),
    "6": ("fig6_estimate",
        "The response of the price has the size that the model predicts. (a) Change in the price against the supply lost, on "
        "logarithmic scales, so that a constant elasticity is a straight line. The towns are adjusted for the distance to the "
        "nearest mill, and the line has the estimated slope of {slopes.price.est:2}. The shaded range is what the model gives "
        "for supply elasticities from {model.supply_low:2} to {model.supply_high:2} and a demand elasticity of "
        "{model.demand:2}. (b) The estimate with its {level:0}% interval and the range of the model. Invented data.",
        "A scatter plot of 48 towns with a rising line inside the shaded range of the model, and the estimated slope beside "
        "that range."),
    "7": ("fig7_checks",
        "The estimate keeps its size under other choices, and the relation is absent before the closure. The diamond is the "
        "main result, filled circles are checks that were planned in advance, and the open circle is a check that was added "
        "later. Lines are {level:0}% intervals. Invented data.",
        "Six estimates with intervals. Five lie inside the range of the model and the one for the first year lies at zero."),
    "8": ("fig8_explanations",
        "Only a loss of supply predicts all four signs that were measured. (a) Slope of each outcome on the loss of supply, "
        "with {level:0}% intervals. (b) The sign that each explanation predicts. A slope counts as no change when its "
        "interval includes zero. Invented data.",
        "Four measured slopes beside a table of predicted signs. The first explanation agrees with all four, the second with "
        "three and the third with one."),
    "A1": ("figA1_goods",
        "The goods that came over the pass became dearer, and local goods hardly moved. Each cell compares one good in one "
        "month with its mean in the first year. In the full months of the closure, {goods.carried:0}% of the cells of the "
        "carried goods and {goods.local:0}% of the cells of the local goods were dearer by {goods.threshold:0}% or more. An "
        "empty frame marks a month in which the good was not sold. Invented data.",
        "A grid of twelve goods and 24 months. Dark cells fill the upper half of the grid during the closure."),
}


def _draw_one(job):
    number, out = job
    return FIGURES[number](invent_data(), fs.Facts(Path(out) / "facts.json"), out)


def draw(out, only=None, sheet=False, workers=1):
    """Analyse the data, draw the figures and write the captions. Several workers draw at the same time."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "facts.json").write_text(json.dumps(analyse(invent_data()), indent=1) + "\n", encoding="utf-8")
    facts, jobs = fs.Facts(out / "facts.json"), [(number, str(out)) for number in only or FIGURES]
    if min(workers, len(jobs)) > 1:
        with ProcessPoolExecutor(min(workers, len(jobs))) as pool:
            list(pool.map(_draw_one, jobs))
    else:
        for job in jobs:
            _draw_one(job)
    lines = [f"**Figure {n}.** {facts.fill(caption)}\n\nAlternative text: {alt}\n"
             for n, (_, caption, alt) in CAPTIONS.items()]
    (out / "captions.md").write_text("\n".join(lines), encoding="utf-8")
    if sheet:
        overview(out)


def overview(out, width=1950, columns=2):
    """All figures on one picture, for a look at the set as a whole."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(fs.font_manager.findfont(fs.PAGE["font"]), 24)
    cell, pad = width // columns, 26
    scale = (cell - 2 * pad) / (fs.PAGE["width"] * 600)
    pictures = []
    for number, (name, *_) in CAPTIONS.items():
        with Image.open(Path(out) / f"{name}.png") as image:
            size = round(image.width * scale), round(image.height * scale)
            pictures.append((number, image.convert("RGB").resize(size, Image.LANCZOS)))
    rows = [pictures[i:i + columns] for i in range(0, len(pictures), columns)]
    heights = [max(picture.height for _, picture in row) + 78 for row in rows]
    page, y = Image.new("RGB", (width, sum(heights) + pad), "white"), pad
    pen = ImageDraw.Draw(page)
    for row, height in zip(rows, heights):
        for k, (number, picture) in enumerate(row):
            pen.text((k * cell + pad, y), f"Figure {number}", fill=fs.MUTED, font=font)
            page.paste(picture, (k * cell + pad, y + 36))
        y += height
    page.save(Path(out) / "gallery.png", optimize=True, dpi=(300, 300))  # a palette of 256 colours would mix some up


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("out")
    ask.add_argument("--only", nargs="*", choices=list(FIGURES))
    ask.add_argument("--sheet", action="store_true", help="also write gallery.png")
    given = ask.parse_args()
    draw(given.out, given.only, given.sheet, workers=4)
