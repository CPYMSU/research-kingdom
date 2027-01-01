"""Cumulative weight by response horizon"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    p = panels[0]
    check(all(abs(a['y'][-1]-1)<.001 for a in p['series']), 'terminal weight')
    lines(axes[0], p, step=True)
