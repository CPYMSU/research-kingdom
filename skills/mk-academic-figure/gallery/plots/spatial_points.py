"""Observed outcomes along a boundary"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    ax, p = axes[0], panels[0]
    x, y = np.meshgrid(p['x'], p['y'])
    ax.grid(False)
    im = ax.scatter(x.ravel(), y.ravel(), c=np.ravel(p['matrix']), cmap='cividis', s=48)
    ax.plot(p['boundary'], p['y'], '--', color=INK)
    fig.colorbar(im, ax=ax, pad=.03, label=p['scale'])
