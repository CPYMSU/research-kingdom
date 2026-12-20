"""Deterministic algebra fixtures only. No empirical findings."""
from math import sqrt, isclose


def check():
    for x, m in [(0, 0), (1, 0), (0, 1), (2, 2), (3, 1)]:
        total, balance = x + m, x - m
        if ((total + balance) / 2, (total - balance) / 2) != (x, m):
            raise ValueError('Inverse failed')
    # X'X/n = I. Objective: squared error/(2n) + 0.5 * L1.
    # Noiseless target Xb. Prediction loss is squared coefficient distance.
    def rotate(b):
        x, y = b
        return ((x + y) / sqrt(2), (x - y) / sqrt(2))

    def loss(b):
        fit = [max(v - .5, 0) + min(v + .5, 0) for v in b]
        return sum((v - w)**2 for v, w in zip(b, fit))

    for name, b, expected in [('total', (1, 1), (.5, .25)),
                              ('export', (sqrt(2), 0), (.25, .5)),
                              ('null', (0, 0), (0, 0))]:
        pair = loss(b), loss(rotate(b))
        if not all(isclose(v, w, abs_tol=1e-12) for v, w in zip(pair, expected)):
            raise ValueError(name)
        print(name, 'original / rotated', *pair)


if __name__ == '__main__':
    check()
