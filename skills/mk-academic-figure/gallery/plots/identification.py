"""Staggered timing and alternative decompositions"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    for ax, p in zip(axes, panels):
        lines(ax, p, dots=True)
