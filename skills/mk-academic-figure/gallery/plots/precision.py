"""Relative interval lengths by horizon"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    check(all(min(a['y'])>0 for a in panels[0]['series']), 'positive ratios')
    lines(axes[0], panels[0], dots=True)
