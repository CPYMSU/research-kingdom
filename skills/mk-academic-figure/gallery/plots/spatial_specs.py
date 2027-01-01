"""How spatial specifications change fitted values"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    for key in ('x','y','boundary'):
        check(panels[0][key] == panels[1][key], 'grid mismatch')
    grid(fig, axes, panels)
