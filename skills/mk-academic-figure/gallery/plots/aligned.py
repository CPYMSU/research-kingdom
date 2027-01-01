"""Import exposure and employment"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    check(panels[0]['x'] == panels[1]['x'], 'align dates')
    for ax, p in zip(axes, panels):
        lines(ax, p)
        ax.set_xticks(p['x'][::max(1,len(p['x'])//3)])
