"""Dynamic estimates around treatment"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    lines(axes[0], panels[0], dots=True, band=True)
