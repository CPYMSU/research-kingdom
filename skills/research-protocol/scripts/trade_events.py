"""Evaluation only. Stream one sorted HS6 directed panel at a time, after candidate lock."""
import argparse
import csv
import math
from itertools import groupby
from pathlib import Path
from blind_study import freeze

KEYS=('i','j','k')
COLS=('flow','other_in','other_out')


def events(rows, threshold=.3, minimum=0):
    if not 0 < threshold < 1 or not math.isfinite(minimum) or minimum<0:
        raise ValueError('Invalid threshold or minimum')
    years={}
    for row in rows:
        year=int(row['year'])
        if year in years:
            raise ValueError('Duplicate year')
        if row['complete'] not in ('0','1'):
            raise ValueError('Explicit coverage flag required')
        years[year]=None
        if row['complete']=='1':
            vals=[float(row[c]) for c in COLS]
            if not all(math.isfinite(x) and x>=0 for x in vals):
                raise ValueError('Check coverage or amounts')
            years[year]=vals
    for t in sorted(years):
        history=[years.get(y) for y in range(t-3,t)]
        now=years[t]
        if not now or not all(history) or any(x[0]<=0 for x in history):
            continue
        base=[sum(x)/3 for x in zip(*history)]
        loss=base[0]-now[0]
        if base[0]<minimum or loss<threshold*base[0]:
            continue
        for h in range(3):
            after=years.get(t+h)
            measures=['']*4
            if after:
                buyer=(after[1]-base[1])/loss
                seller=(after[2]-base[2])/loss
                measures=[buyer,seller,buyer-seller,(after[0]-now[0])/loss]
            yield [t,h,base[0],loss,int(bool(after)),*measures]
        break  # first eligible event in the supplied analysis window


def evaluate(source,out,threshold,minimum):
    last=None
    with source.open(encoding='utf-8-sig',newline='') as f, out.open('x',encoding='utf8',newline='') as dest:
        writer=csv.writer(dest)
        writer.writerow([*KEYS,'t','h','base','gap','observed','buyer','seller','buyer_minus_seller','old_edge_recovery'])
        for group,rows in groupby(csv.DictReader(f),lambda r:tuple(r[k] for k in KEYS)):
            if last is not None and group<=last:
                raise ValueError('Sort by i,j,k before evaluation')
            last=group
            for record in events(rows,threshold,minimum):
                writer.writerow([*group,*record])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('stage',choices=['primary','external'])
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--threshold',type=float,default=.3)
    p.add_argument('--minimum',type=float,required=True)
    a=p.parse_args()
    lock=a.work/'blind'/('candidates.json' if a.stage=='primary' else 'external.json')
    if not lock.is_file():
        p.error('Complete the required freeze first')
    freeze(a.work,lock.stem)
    evaluate(a.source,a.output,a.threshold,a.minimum)
