"""Look for the usual artefacts in the table behind a striking pattern.

structure  rows, gaps, duplicates and changes of source, without printing any outcome
ordinary   the same change, measured by the same rule in every ordinary period
weights    who carries a mean or a slope, and what is left without them
example    write the fictional harbour table used in references/worked-example.md

Reads a CSV or TSV file and uses only the standard library. A CHECK line asks a question. It gives no verdict.
"""
import argparse
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import random
import statistics
import sys


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t" if path.suffix.lower() == ".tsv" else ","))


def number(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def require(rows, *names):
    if not rows:
        raise ValueError("The table has no rows")
    missing = [name for name in names if name and name not in rows[0]]
    if missing:
        raise ValueError("No column named " + ", ".join(missing))


def rank(value):
    """Order periods as numbers where possible and as text otherwise."""
    as_number = number(value)
    return (0, as_number, "") if as_number is not None else (1, 0, value)


def reserve(rows, time, start):
    """Split off the reserved periods, from `start` onwards."""
    if start is None:
        return rows, []
    seen = [row for row in rows if rank(row[time]) < rank(start)]
    return seen, [row for row in rows if rank(row[time]) >= rank(start)]


def structure(rows, time, key, start=None, labels=None, gap=0.2, shift=0.3):
    require(rows, time, *key, *(labels or []))
    seen, held = reserve(rows, time, start)
    names, checks, columns = list(rows[0]), [], {}
    for name in names:
        filled = [row[name] for row in seen if row[name] not in ("", None)]
        numeric = sum(number(value) is not None for value in filled)
        columns[name] = {"filled": len(filled), "numeric": bool(filled) and numeric == len(filled),
                         "distinct": len(set(filled))}
    repeats = sum(count - 1 for count in Counter(tuple(row.values()) for row in seen).values())
    if repeats:
        checks.append(f"{repeats} rows repeat another row exactly. Remove them before any sum.")
    if key:
        distinct = {tuple(row.values()): tuple(row[k] for k in (*key, time)) for row in seen}
        same = sum(count > 1 for count in Counter(distinct.values()).values())
        if same:
            checks.append(f"{same} combinations of {'+'.join((*key, time))} have several rows that differ. "
                          "Totals may be stored beside their parts, or the key may lack a column.")
    periods, before = [], None
    for period in sorted({row[time] for row in rows}, key=rank):
        is_held = bool(held) and rank(period) >= rank(start)
        part = [row for row in (held if is_held else seen) if row[time] == period]
        units = {tuple(row[k] for k in key) for row in part} if key else set()
        entry = {"period": period, "rows": len(part), "units": len(units) if key else None, "reserved": is_held}
        if is_held:
            entry["filled"] = {name: sum(row[name] not in ("", None) for row in part) for name in names}
        elif before is not None:
            old_period, old_units, old_part = before
            if key:
                entry["new"], entry["gone"] = len(units - old_units), len(old_units - units)
                if old_units and max(entry["new"], entry["gone"]) > gap * len(old_units):
                    checks.append(f"{period}: {entry['new']} units appear and {entry['gone']} disappear, out of "
                                  f"{len(old_units)} in {old_period}. Compare units present in every period.")
            for name in labels or [n for n, c in columns.items()
                                   if not c["numeric"] and 1 < c["distinct"] <= 20 and n != time and n not in key]:
                old, new = (Counter(row[name] for row in p) for p in (old_part, part))
                share = {v: (old[v] / len(old_part), new[v] / len(part)) for v in {*old, *new}}
                if sum(abs(a - b) for a, b in share.values()) / 2 > shift:
                    text = ", ".join(f"{v or 'blank'} {a:.0%} to {b:.0%}" for v, (a, b) in sorted(share.items()))
                    checks.append(f"{period}: the mix of `{name}` changes ({text}). "
                                  "Rebuild the outcome from one source or definition.")
        if not is_held:
            before = (period, units, part)
        periods.append(entry)
    return {"rows": len(seen), "reserved": len(held), "columns": columns, "repeats": repeats,
            "periods": periods, "checks": checks}


def ordinary(rows, unit, time, value, base, event, start=None, low=None, high=None, group=None):
    require(rows, time, value, group, *unit)
    rows, held = reserve(rows, time, start)
    times = sorted({row[time] for row in rows}, key=rank)
    for period in (base, event):
        if period not in times:
            raise ValueError(f"Period {period} is absent or reserved")
    gap = times.index(event) - times.index(base)
    if gap < 1:
        raise ValueError("The event must come after the base period")
    cells, member = defaultdict(dict), {}
    for row in rows:
        name, amount = tuple(row[u] for u in unit), number(row[value])
        if amount is None:
            continue
        if row[time] in cells[name]:
            raise ValueError(f"{'+'.join(name)} has two rows in {row[time]}. Add the missing key to --unit")
        cells[name][row[time]] = amount
        if group:
            if member.setdefault(name, row[group]) != row[group]:
                raise ValueError(f"{'+'.join(name)} changes its {group}. Fix each unit's group in the base period")
    sides = sorted(set(member.values()), key=rank)
    if group and len(sides) != 2:
        raise ValueError("--group needs a column with exactly two values")

    def change(first, last, size, inside=True):
        moves, entered, left = defaultdict(list), 0, 0
        for name, path in cells.items():
            old, new = path.get(first, 0), path.get(last, 0)
            level = size(old, new)
            if ((low is not None and level < low) or (high is not None and level > high)) == inside:
                continue
            if old > 0 and new > 0:
                moves[member.get(name)].append(math.log(new / old))
            entered += old <= 0 < new
            left += new <= 0 < old
        if group:
            if not (moves[sides[0]] and moves[sides[1]]):
                return None
            mean, middle = (f(moves[sides[1]]) - f(moves[sides[0]]) for f in (statistics.fmean, statistics.median))
        elif moves[None]:
            mean, middle = statistics.fmean(moves[None]), statistics.median(moves[None])
        else:
            return None
        return {"units": sum(map(len, moves.values())), "mean": mean, "median": middle, "entered": entered, "left": left}

    pairs = []
    for first, last in zip(times, times[gap:]):
        kind = "event" if (first, last) == (base, event) else (
            "ordinary" if rank(last) <= rank(base) or rank(first) > rank(event) else "touches the event")
        found = change(first, last, lambda old, new: old)
        if found:
            pairs.append({"from": first, "to": last, "kind": kind, **found})
    main = next((pair for pair in pairs if pair["kind"] == "event"), None)
    if main is None:
        raise ValueError("No unit has positive values in both the base and the event period")
    usual = [pair["mean"] for pair in pairs if pair["kind"] == "ordinary"]
    larger = sum(mean * main["mean"] > 0 and abs(mean) >= abs(main["mean"]) for mean in usual)
    result = {"pairs": pairs, "ordinary": len(usual), "as_large": larger, "groups": sides, "reserved": len(held),
              "excess": main["mean"] - statistics.fmean(usual) if usual else None, "checks": []}
    if len(usual) < 3:
        result["checks"].append("Fewer than three ordinary periods. Compare with units the event did not reach.")
    if larger:
        result["checks"].append(f"{larger} of {len(usual)} ordinary periods show a change at least as large in the same "
                                "direction. The event may have added nothing.")
    elif usual and main["mean"] and abs(result["excess"]) < abs(main["mean"]) / 2:
        result["checks"].append("More than half of the change also appears in ordinary periods. Report the excess.")
    if low is not None or high is not None:
        both = change(base, event, lambda old, new: (old + new) / 2)
        others = change(base, event, lambda old, new: old, inside=False)
        result["both_periods"], result["others"] = both, others
        if others and others["mean"] * main["mean"] > 0 and abs(others["mean"]) >= abs(main["mean"]) / 2:
            result["checks"].append(f"Units outside the size limits changed by {others['mean']:+.3f} in the same period. "
                                    "The change is not special to the units chosen.")
        if both and (both["mean"] * main["mean"] < 0 or abs(both["mean"]) < abs(main["mean"]) / 2):
            result["checks"].append(f"Choosing units by their average size in both periods gives {both['mean']:+.3f} instead "
                                    f"of {main['mean']:+.3f}. Selection on the base period produces much of the change.")
    return result


def estimate(data):
    """Weighted mean of y, or the weighted slope of y on x with an intercept."""
    total = math.fsum(w for _, _, w in data)
    if total <= 0:
        return None
    y0 = math.fsum(w * y for _, y, w in data) / total
    if data[0][0] is None:
        return y0
    x0 = math.fsum(w * x for x, _, w in data) / total
    spread = math.fsum(w * (x - x0) ** 2 for x, _, w in data)
    return math.fsum(w * (x - x0) * (y - y0) for x, y, w in data) / spread if spread > 1e-12 * total else None


def differs(value, main):
    """The sign changes, or the gap exceeds half of the larger estimate."""
    return value is not None and (value * main < 0 or abs(value - main) > max(abs(value), abs(main)) / 2)


def weights(rows, y, x=None, weight=None, unit=None, group=None, top=5):
    require(rows, y, x, weight, group, *(unit or []))
    data, dropped = [], 0
    for i, row in enumerate(rows, 1):
        values = [number(row[y]), number(row[x]) if x else None, number(row[weight]) if weight else 1.0]
        if values[0] is None or (x and values[1] is None) or values[2] is None or values[2] < 0:
            dropped += 1
            continue
        name = "+".join(row[u] for u in unit) if unit else f"row {i}"
        data.append((name, row[group] if group else "", values[1], values[0], values[2]))
    if not data:
        raise ValueError("No complete rows")
    plain = [(a, b, w) for _, _, a, b, w in data]
    main = estimate(plain)
    if main is None:
        raise ValueError("The weights or the explanatory variable do not vary")
    # Each row's share of the information: its weight, times its squared distance from the mean of x.
    total = math.fsum(w for _, _, w in plain)
    x0 = math.fsum(w * a for a, _, w in plain) / total if x else 0
    share = defaultdict(float)
    for name, _, a, _, w in data:
        share[name] += w * (a - x0) ** 2 if x else w
    whole = math.fsum(share.values())
    ranked = sorted(((value / whole, name) for name, value in share.items()), reverse=True)
    without = []
    for part, name in ranked[:top]:
        rest = [(a, b, w) for n, _, a, b, w in data if n != name]
        without.append({"unit": name, "share": part, "estimate": estimate(rest) if rest else None})
    result = {"kind": "slope" if x else "mean", "rows": len(data), "incomplete": dropped, "units": len(share),
              "estimate": main, "unweighted": estimate([(a, b, 1.0) for a, b, _ in plain]),
              "top_five": sum(part for part, _ in ranked[:5]),
              "effective_units": 1 / math.fsum(part ** 2 for part, _ in ranked), "without": without, "checks": []}
    checks = result["checks"]
    if weight and differs(result["unweighted"], main):
        checks.append(f"The weighted result is {main:+.3f} and the unweighted result is {result['unweighted']:+.3f}. "
                      "Say which question each one answers.")
    checks += [f"Without {item['unit']} the result moves from {main:+.3f} to {item['estimate']:+.3f}."
               for item in without if differs(item["estimate"], main)]
    if ranked[0][0] > 0.25 and len(ranked) > 4:
        checks.append(f"{ranked[0][1]} alone carries {ranked[0][0]:.0%} of this result.")
    if group:
        groups = defaultdict(list)
        for _, name, a, b, w in data:
            groups[name].append((a, b, w))
        found = {name: estimate(part) for name, part in sorted(groups.items(), key=lambda item: rank(item[0]))}
        result["groups"] = {name: {"rows": len(groups[name]), "estimate": value} for name, value in found.items()}
        known = [value for value in found.values() if value is not None]
        result["mean_of_groups"] = statistics.fmean(known) if known else None
        result["difference"] = known[1] - known[0] if len(found) == len(known) == 2 else None
        against = [name for name, value in found.items() if value is not None and value * main < 0]
        if against:
            checks.append("Opposite sign in " + ", ".join(f"{group}={name}" for name in against[:8]) + ".")
    return result


def example(seed=11):
    """60 fictional harbours, 2015-2024. Three patterns are artefacts and one is real."""
    draw = random.Random(seed)
    rows = []
    for i in range(1, 61):
        region, store = "north" if i <= 30 else "south", int(i % 3 == 0)
        size = 30000 if i == 7 else draw.uniform(250, 500)
        for kind in ("cod", "oyster"):
            normal, price = size if kind == "cod" else size / 10, 20.0 if kind == "cod" else 90.0
            slip = 0.0
            for year in range(2015, 2025):
                old, slip = slip, draw.gauss(0, 0.30)
                move = slip - old
                response = 0.60 if i == 7 else -0.15 if store and kind == "cod" else -0.50
                step = response * move + draw.gauss(0, 0.04)
                price *= math.exp(step)
                both = year < 2021 and region == "north"
                rows.append({"harbour": f"H{i:02d}", "region": region, "kind": kind, "cold_store": store, "year": year,
                             "report": "buyer and seller" if both else "seller", "tonnes": f"{normal * math.exp(slip):.1f}",
                             "price": f"{price * (1.25 if both else 1):.2f}", "seller_price": f"{price:.2f}",
                             "catch_change": f"{move:.4f}" if year > 2015 else "",
                             "price_change": f"{step:.4f}" if year > 2015 else ""})
    return rows


def show(result, mode):
    out = []
    if mode == "structure":
        out.append(f"{result['rows']} rows examined, {result['reserved']} reserved rows counted only.")
        width = max(6, *map(len, result["columns"]))
        out.append("column".ljust(width) + "    filled  distinct  type")
        for name, c in result["columns"].items():
            out.append(f"{name.ljust(width)}{c['filled']:10d}{c['distinct']:10d}  {'number' if c['numeric'] else 'text'}")
        out.append("period        rows     units       new      gone")
        for p in result["periods"]:
            cells = "".join(f"{'' if p.get(k) is None else p[k]:>10}" for k in ("rows", "units", "new", "gone"))
            out.append(f"{p['period']:<8}{cells}" + ("  reserved" if p["reserved"] else ""))
        for p in result["periods"]:
            if p["reserved"]:
                out.append(f"{p['period']} filled: " + ", ".join(f"{k} {v}" for k, v in p["filled"].items()))
    elif mode == "ordinary":
        what = f"{result['groups'][1]} minus {result['groups'][0]}, " if result["groups"] else ""
        out.append(f"Log change between periods, {what}same rule for every pair")
        out.append("from      to           units      mean    median   entered      left")
        for p in result["pairs"]:
            out.append(f"{p['from']:<10}{p['to']:<10}{p['units']:>8}{p['mean']:>+10.3f}{p['median']:>+10.3f}"
                       f"{p['entered']:>10}{p['left']:>10}" + ("" if p["kind"] == "ordinary" else f"  {p['kind']}"))
        if result["excess"] is not None:
            out.append(f"At least as large in {result['as_large']} of {result['ordinary']} ordinary periods. "
                       f"Event minus ordinary average: {result['excess']:+.3f}")
        for name, text in (("both_periods", "chosen by average size in both periods"), ("others", "outside the size limits")):
            if result.get(name):
                out.append(f"Event period, units {text}: {result[name]['mean']:+.3f} ({result[name]['units']} units)")
    else:
        rest = f", {result['incomplete']} incomplete rows left out" if result["incomplete"] else ""
        out.append(f"{result['kind'].capitalize()} from {result['rows']} rows and {result['units']} units{rest}")
        plain = result["unweighted"]
        out.append(f"as specified {result['estimate']:+.3f}, unweighted " + ("n/a" if plain is None else f"{plain:+.3f}"))
        out.append(f"the five heaviest units carry {result['top_five']:.0%} of the result, "
                   f"which rests on about {result['effective_units']:.1f} equal units")
        for item in result["without"]:
            value = "n/a" if item["estimate"] is None else f"{item['estimate']:+.3f}"
            out.append(f"without {item['unit']}, which carries {item['share']:.0%}: {value}")
        for name, item in result.get("groups", {}).items():
            value = "n/a" if item["estimate"] is None else f"{item['estimate']:+.3f}"
            out.append(f"group {name}: {value} from {item['rows']} rows")
        if result.get("difference") is not None:
            low, high = result["groups"]
            out.append(f"group {high} minus group {low}: {result['difference']:+.3f}")
        elif result.get("mean_of_groups") is not None:
            out.append(f"mean of the groups {result['mean_of_groups']:+.3f}")
    return "\n".join(out + ["CHECK  " + text for text in result["checks"]])


def names(text):
    return [name.strip() for name in text.split(",") if name.strip()]


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    modes = parser.add_subparsers(dest="mode", required=True)
    one = modes.add_parser("structure")
    one.add_argument("file", type=Path)
    one.add_argument("--time", required=True)
    one.add_argument("--key", type=names, default=[], help="columns that identify a unit")
    one.add_argument("--labels", type=names, help="columns whose mix is compared between periods, by default short text columns")
    one = modes.add_parser("ordinary")
    one.add_argument("file", type=Path)
    for name in ("--unit", "--time", "--value", "--from", "--event"):
        one.add_argument(name, required=True, type=names if name == "--unit" else str,
                         dest="base" if name == "--from" else None)
    one.add_argument("--min-base", type=float, help="keep units at least this large in the base period")
    one.add_argument("--max-base", type=float, help="keep units at most this large in the base period")
    one.add_argument("--group", help="column with two values, to compare one group with the other")
    one = modes.add_parser("weights")
    one.add_argument("file", type=Path)
    one.add_argument("--y", required=True)
    one.add_argument("--x", help="explanatory variable. Without it the mean of y is examined")
    one.add_argument("--weight")
    one.add_argument("--unit", type=names)
    one.add_argument("--group", help="episode, industry or class to estimate separately")
    one.add_argument("--time")
    one = modes.add_parser("example")
    one.add_argument("file", type=Path)
    for name in ("structure", "ordinary", "weights"):
        modes.choices[name].add_argument("--hold-out", help="reserve this period and all later ones")
        modes.choices[name].add_argument("--where", action="append", default=[], metavar="COLUMN=VALUE")
        modes.choices[name].add_argument("--json", type=Path, help="also save the result to a new file")
    args = parser.parse_args()
    try:
        if args.mode == "example":
            rows = example()
            with args.file.open("x", encoding="utf-8", newline="") as out:
                writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
            print(f"Wrote {len(rows)} fictional rows to {args.file}")
            return 0
        rows = read(args.file)
        for text in args.where:
            column, _, value = text.partition("=")
            require(rows, column)
            rows = [row for row in rows if row[column] == value]
        if args.mode == "structure":
            result = structure(rows, args.time, args.key, args.hold_out, args.labels)
        elif args.mode == "ordinary":
            result = ordinary(rows, args.unit, args.time, args.value, args.base, args.event, args.hold_out,
                              args.min_base, args.max_base, args.group)
        else:
            if args.hold_out:
                require(rows, args.time or "")
                if not args.time:
                    raise ValueError("--hold-out also needs --time")
                rows, _ = reserve(rows, args.time, args.hold_out)
            result = weights(rows, args.y, args.x, args.weight, args.unit, args.group)
        print(show(result, args.mode))
        if args.json:
            with args.json.open("x", encoding="utf-8") as out:
                json.dump(result, out, ensure_ascii=False, indent=1)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
