"""Render a single case from arrays. No model fitting or implicit file writes."""
import argparse
import importlib.util
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT/'index.json').read_text(encoding='utf8'))
INK, BLUE, RED, GREEN = '#142D42', '#146699', '#BD501D', '#137863'
COLORS = (BLUE, RED, GREEN, INK)
STYLES = ('-', '--', '-.', ':')
MARKS = ('o', 's', '^', 'D')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def values(v, n=None):
    a = np.asarray(v, dtype=float)
    check(a.ndim == 1 and a.size and np.isfinite(a).all(), 'expected finite vector')
    check(n is None or a.size == n, 'length mismatch')
    return a


def validate(d):
    check(type(d['synthetic']) is bool and d['source'].strip(), 'input provenance')
    check(d['title'].strip() and d['note'].strip(), 'title and note required')
    check(len(d['panels']) in (1, 2), 'panel count')
    for p in d['panels']:
        check(p['xlabel'] and p['ylabel'], 'supply units')
        x = values(p['x'])
        if 'matrix' in p:
            y = values(p['y'])
            z = np.asarray(p['matrix'], dtype=float)
            check(z.shape == (len(y), len(x)) and np.isfinite(z).all(), 'grid')
            check(all((np.diff(t) > 0).all() and np.allclose(np.diff(t), np.diff(t)[0])
                      for t in (x, y) if len(t)>1), 'uniform ascending grid required')
            check(min(len(x), len(y)) > 1, 'empty grid axis')
            if 'boundary' in p:
                values(p['boundary'], len(y))
            continue
        if 'labels' in p:
            check(len(set(p['labels'])) == len(p['labels']) == len(x), 'labels')
        check(1 <= len(p['series']) <= 4, 'one to four series')
        for s in p['series']:
            yy = values(s['y'], len(x))
            check(s['name'].strip(), 'series name')
            if 'lo' in s or 'hi' in s:
                check((values(s['lo'], len(x)) <= yy).all() and
                      (yy <= values(s['hi'], len(x))).all(), 'interval bounds')
            if 'fit' in s:
                values(s['fit'], len(x))


def lines(ax, p, dots=False, band=False, step=False):
    x = values(p['x'])
    check((np.diff(x)>0).all(), 'line support must increase')
    for i, s in enumerate(p['series']):
        if band:
            ax.fill_between(x, s['lo'], s['hi'], color=COLORS[i], alpha=.14)
        ax.plot(x, s['y'], STYLES[i], color=COLORS[i], label=s['name'],
                marker=MARKS[i] if dots else None, ms=3.5,
                drawstyle='steps-post' if step else 'default')
    legend(ax, p)


def legend(ax, p):
    if len(p['series']) > 1:
        ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.01), frameon=False,
                  ncol=2, handlelength=2, columnspacing=1.25, borderaxespad=0)


def grid(fig, axes, panels, limits=None):
    all_z = np.array([p['matrix'] for p in panels])
    lo, hi = limits or (all_z.min(), all_z.max())
    check(lo <= all_z.min() <= all_z.max() <= hi and hi > lo, 'colour range')
    for ax, p in zip(axes, panels):
        ax.grid(False)
        x, y = values(p['x']), values(p['y'])
        dx, dy = (x[1]-x[0])/2, (y[1]-y[0])/2
        im = ax.imshow(p['matrix'], origin='lower', interpolation='nearest',
                       cmap='cividis', vmin=lo, vmax=hi, aspect='auto',
                       extent=(x[0]-dx, x[-1]+dx, y[0]-dy, y[-1]+dy))
        if 'boundary' in p:
            ax.plot(p['boundary'], y, color='white', lw=2.7)
            ax.plot(p['boundary'], y, '--', color=INK, lw=1.25)
    check(len({p['scale'] for p in panels}) == 1, 'incompatible units')
    bar = fig.colorbar(im, ax=axes, pad=.035, fraction=.045, aspect=22)
    bar.set_label(panels[0]['scale'])
    bar.outline.set_visible(False)


def render(key, d, destination, formats=('png', 'svg', 'pdf'), neutral=False):
    row = CASES[key]
    validate(d)
    check(d['id'] == key, 'wrong template')
    ref = json.loads((ROOT/'data'/f'{key}.json').read_text())
    check(len(ref['panels']) == len(d['panels']), 'template panels')
    for template, panel in zip(ref['panels'], d['panels']):
        check(template.keys() == panel.keys(), 'use the example panel schema')
        if 'series' in template:
            check(len(template['series']) == len(panel['series']), 'wrong series count')
            for a, b in zip(template['series'], panel['series']):
                check(a.keys() == b.keys(), 'series schema')
        for line in ('hline', 'vline'):
            if line in panel:
                check(np.isfinite(panel[line]), 'non-finite reference')
    if not d['synthetic']:
        check(d['source'] != ref['source'] and d['panels'] != ref['panels'],
              'do not relabel the example')
    spec = importlib.util.spec_from_file_location(key, ROOT/'plots'/f'{key}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    count = len(d['panels'])
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':9, 'axes.labelsize':9,
                         'legend.fontsize':8, 'xtick.labelsize':8, 'ytick.labelsize':8,
                         'axes.spines.right':False, 'axes.spines.top':False,
                         'axes.edgecolor':'#A1AEB7', 'axes.labelcolor':INK, 'text.color':INK,
                         'xtick.color':INK, 'ytick.color':INK, 'axes.axisbelow':True,
                         'pdf.fonttype':42, 'svg.fonttype':'none', 'text.parse_math':False,
                         'lines.linewidth':1.85, 'text.usetex':False})
    fig, axs = plt.subplots(1, count, figsize=(7.2, 3.95))
    axes = list(np.atleast_1d(axs))
    fig.subplots_adjust(left=.115, right=.955, top=.696, bottom=.225, wspace=.39)
    fig.text(.045,.927, (row['journal']+'   /   '+key.upper()) if d['synthetic'] else 'RESEARCH FIGURE', color=BLUE, weight='bold', size=8)
    fig.text(.955,.927,'SYNTHETIC DATA' if d['synthetic'] else 'REVIEW COPY',
             color=RED, ha='right', weight='bold', size=8)
    fig.text(.045,.83,d['title'],weight='bold',size=14)
    fig.text(.045,.046,d['note'],size=8,color='#40596B')
    if neutral:
        for t in fig.texts:
            t.set_visible(False)
        fig.subplots_adjust(top=.82, bottom=.16)
    for ax, p in zip(axes, d['panels']):
        ax.grid(axis='y', color='#DFE6EA', linewidth=.65)
        ax.tick_params(length=2.5)
        ax.set(xlabel=p['xlabel'], ylabel=p['ylabel'])
        discrete = np.equal(p['x'], np.round(p['x'])).all() and key != 'forest'
        ax.xaxis.set_major_locator(MaxNLocator(5 if count == 2 else 8, integer=discrete))
        if 'vline' in p:
            ax.axvline(p['vline'], color='#667985', lw=1, ls=':')
        if 'hline' in p:
            ax.axhline(p['hline'], color='#667985', lw=1, ls=':')
    try:
        module.draw(fig, axes, d['panels'])
        fig.canvas.draw()
        for t in fig.texts + [lab for a in fig.axes for lab in (a.xaxis.label, a.yaxis.label)]:
            if not t.get_text() or not t.get_visible():
                continue
            b = t.get_window_extent()
            check(b.x0>=0 and b.y0>=0 and b.x1<=fig.bbox.width and b.y1<=fig.bbox.height,
                  'text outside figure: '+t.get_text())
        destination.mkdir(parents=True, exist_ok=True)
        for fmt in formats:
            path = destination/f'{key}.{fmt}'
            with path.open('xb') as stream:
                fig.savefig(stream, format=fmt, dpi=160 if fmt=='png' else 300)
    finally:
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', nargs='?', choices=[*CASES,'all'])
    parser.add_argument('--search', help='journal, method, keyword or figure ID')
    parser.add_argument('--data', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--neutral', action='store_true', help='hide template text for private screening')
    parser.add_argument('--png-only', action='store_true')
    a = parser.parse_args()
    if a.search or not a.case:
        for key, row in CASES.items():
            if (a.search or '').casefold() in (key+json.dumps(row, ensure_ascii=False)).casefold():
                print(key, row['journal'], row['label'], row['figure'])
        return
    if not a.out or (a.case == 'all' and a.data):
        parser.error('provide --out and use one case per custom --data')
    for key in CASES if a.case == 'all' else [a.case]:
        d = json.loads((a.data or ROOT/'data'/f'{key}.json').read_text(encoding='utf8'))
        render(key, d, a.out, ('png',) if a.png_only or a.neutral else ('png','svg','pdf'), neutral=a.neutral)


if __name__ == '__main__':
    main()
