"""Density near a tax kink"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    a, p = axes[0], panels[0]
    x = values(p['x'])
    check(len(x)>1 and np.allclose(np.diff(x), x[1]-x[0]) and x[1]>x[0], 'bin width')
    check(min(p['series'][0]['y'])>=0, 'negative counts')
    a.bar(x, p['series'][0]['y'], width=.88*(x[1]-x[0]), color=BLUE)
    a.lines[0].set_zorder(4)
    a.lines[0].set_color(RED)
    a.lines[0].set_linestyle('--')
