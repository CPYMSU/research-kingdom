"""Correlates of upward mobility"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    fig.subplots_adjust(left=.24)
    ax, p = axes[0], panels[0]
    a = p['series'][0]
    check(min(a['lo'])>=-1 and max(a['hi'])<=1, 'correlation bounds')
    ax.axvline(0, color=INK, lw=.9, ls=':')
    ax.hlines(p['x'], a['lo'], a['hi'], color=BLUE, lw=1.6)
    ax.scatter(a['y'], p['x'], marker='s', s=22, color=BLUE)
    ax.set_yticks(p['x'], p['labels'])
    ax.invert_yaxis()
    ax.margins(y=.15)
