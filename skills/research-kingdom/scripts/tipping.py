"""Show where a stock under pressure stops returning, and how late help may come.

The model is the textbook case of May (Nature 269, 1977, pages 471 to 477). A stock x renews itself and is drained:
    change of x = x * (1 - x / size) - pressure * x**2 / (1 + x**2)
It serves to learn the terms. A study needs the equation of its own system and its own data.
"""
import argparse


def change(x, pressure, size=10.0):
    return x * (1 - x / size) - pressure * x * x / (1 + x * x)


def states(pressure, size=10.0, steps=20000):
    """Every level above zero at which the stock stands still, with True when it returns there after a small push."""
    found, step = [], size / steps
    before = change(step / 2, pressure, size)
    for place in range(1, steps + 1):
        x = step * (place + 0.5)
        now = change(x, pressure, size)
        if before > 0 >= now or before < 0 <= now:
            found.append((x - step * now / (now - before), before > 0))
        before = now
    return found


def limits(size=10.0, places=4):
    """The pressure below which only the high state exists, and the one above which only the low state does."""
    def edge(low, high, inside):
        while high - low > 10 ** -places:
            middle = (low + high) / 2
            low, high = (middle, high) if inside(middle) else (low, middle)
        return (low + high) / 2

    grid = [value / 100 for value in range(50, 500)]
    both = [value for value in grid if len(states(value, size, 4000)) == 3]
    if not both:
        return None
    return (edge(both[0] - 0.01, both[0], lambda value: len(states(value, size)) < 3),
            edge(both[-1], both[-1] + 0.01, lambda value: len(states(value, size)) == 3))


def recovers(decision, cut, delay=0.0, start=1.0, rise=0.02, size=10.0, span=600.0, step=0.05):
    """Let the pressure rise, decide at `decision`, lower the pressure to `cut` after `delay`, and see who wins."""
    x, time = states(start, size)[-1][0], 0.0
    while time < decision + delay:
        x += step * change(x, start + rise * time, size)
        time += step
    for _ in range(int(span / step)):
        x += step * change(x, cut, size)
    middle = [level for level, stable in states(cut, size) if not stable]
    return x > middle[0] if middle else x > size / 2


def last_moment(cut, delay=0.0, **world):
    """The latest decision after which the stock still returns to its high state. None when it returns in any case."""
    low, high = 0.0, 300.0
    if recovers(high, cut, delay, **world):
        return None
    if not recovers(low, cut, delay, **world):
        raise ValueError("This cut never brings the stock back.")
    while high - low > 0.1:
        middle = (low + high) / 2
        low, high = (middle, high) if recovers(middle, cut, delay, **world) else (low, middle)
    return low


def mildest(year, delay=0.0, start=1.0, rise=0.02, size=10.0):
    """The highest pressure to which a decision in this year may still go so that the stock returns."""
    low, high = 1.0, start + rise * (year + delay)
    if recovers(year, high, delay, start, rise, size):
        return high
    while high - low > 0.005:
        middle = (low + high) / 2
        low, high = (middle, high) if recovers(year, middle, delay, start, rise, size) else (low, middle)
    return low


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rise", type=float, default=0.02, help="growth of the pressure per year, from 1")
    parser.add_argument("--delay", type=float, default=10, help="years between a decision and its effect")
    parser.add_argument("--cut", type=float, nargs="+", default=[2.4, 2.0, 1.5], help="pressure after the decision")
    args = parser.parse_args()
    back, over = limits()
    crossing = (over - 1) / args.rise
    print(f"The high state disappears when the pressure passes {over:.2f}, in year {crossing:.0f}.")
    print(f"The low state disappears only when the pressure falls below {back:.2f}.")
    print("pressure after the decision | last year to decide | last year with the delay")
    for cut in args.cut:
        found = [last_moment(cut, delay, rise=args.rise) for delay in (0, args.delay)]
        print(f"{cut:.2f} | " + " | ".join("any" if year is None else f"{year:.0f}" for year in found))
    print("year of the decision | mildest pressure that still brings the stock back, with the delay")
    for year in range(max(0, round(crossing - args.delay)), round(crossing) + 11, 2):
        print(f"{year} | {mildest(year, args.delay, rise=args.rise):.1f}")


if __name__ == "__main__":
    main()
