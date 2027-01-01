"""Legal and placebo cutoffs"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    ax, p = axes[0], panels[0]
    x = values(p['x'])
    check((np.diff(x)>0).all(), 'order running variable')
    for i, a in enumerate(p['series']):
        for side in (x < p['vline'], x >= p['vline']):
            check(side.sum()>=2, 'insufficient support')
            ax.plot(x[side], values(a['y'])[side], ('o-', 's--')[i],
                    color=(BLUE, RED)[i], ms=4, label=a['name'] if side[0] else None)
    legend(ax, p)
