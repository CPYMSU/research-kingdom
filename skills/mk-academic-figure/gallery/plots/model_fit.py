"""Homeownership in the model and the data"""
from engine import BLUE, RED, INK, grid, lines, legend, values, check, np


def draw(fig, axes, panels):
    ax, p = axes[0], panels[0]
    a, b = p['series']
    ax.scatter(p['x'], a['y'], label=a['name'], color=BLUE, s=22)
    ax.plot(p['x'], b['y'], label=b['name'], color=RED)
    legend(ax,p)
