"""Policy weights across resistance ranks"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    p = panels[0]
    x = values(p['x'])
    for a in p['series']:
        y = values(a['y'])
        area = np.sum(np.diff(x)*(y[1:]+y[:-1])/2)
        check(abs(area-1)<.005, 'weights must integrate to one')
    lines(axes[0], p)
