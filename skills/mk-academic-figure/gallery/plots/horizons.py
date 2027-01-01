"""Estimator comparisons across horizons"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    ax, p = axes[0], panels[0]
    x = values(p['x'])
    check(len(x)>1 and min(np.diff(x))>0, 'ordered horizons')
    for i, a in enumerate(p['series']):
        y = values(a['y'])
        offset = (i-.5)*.16*min(np.diff(x))
        ax.errorbar(x+offset, y, yerr=[y-a['lo'], a['hi']-y],
                    fmt=('o','s')[i], color=(BLUE,RED)[i], ms=4, capsize=3, label=a['name'])
    ax.set_xticks(x)
    legend(ax,p)
