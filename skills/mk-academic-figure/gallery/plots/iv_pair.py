"""First stage and reduced form"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    check(panels[0]['x'] == panels[1]['x'], 'instrument mismatch')
    for ax, p in zip(axes, panels):
        x = values(p['x'])
        a = p['series'][0]
        order = np.argsort(x)
        ax.scatter(x, a['y'], color=BLUE, s=13, alpha=.52, lw=0)
        ax.plot(x[order], values(a['fit'])[order], color=RED)
