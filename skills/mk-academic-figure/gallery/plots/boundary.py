"""Assignment on either side of a boundary"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    check(np.isin(panels[0]['matrix'], [0,1]).all(), 'binary assignment')
    grid(fig, axes, panels, (0,1))
    fig.axes[-1].set_yticks([0,1])
