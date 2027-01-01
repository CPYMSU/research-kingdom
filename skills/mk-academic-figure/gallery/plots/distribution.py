"""Earnings before and after a first birth"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    p = panels[0]
    for a in p['series']:
        check(min(a['y']) >= 0 and abs(sum(a['y'])-100)<.01, 'bin shares')
    lines(axes[0], p)
    axes[0].set_ylim(bottom=0)
