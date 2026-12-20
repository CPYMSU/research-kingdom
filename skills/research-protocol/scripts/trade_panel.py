"""Normalize one audited global HS6 slice. Custodian only, never a model input."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from collections import Counter


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):
            h.update(chunk)
    return h.hexdigest()


def code(x, width):
    x=x.strip()
    if not x.isascii() or not x.isdigit() or len(x)>width:
        raise ValueError('Invalid code: '+x)
    return x.zfill(width)


def amount(x,scale=1):
    if x.strip().upper() in ('','NA','NULL','N/A','NAN'):
        return None
    v=float(x)*scale
    if not math.isfinite(v) or v<0:
        raise ValueError('Invalid amount')
    return v


def convert(row, source, period, hs, allowed, stats):
    if source=='baci':
        if row['t'].strip()!=period:
            raise ValueError('Mixed periods')
        i,j,k=row['i'],row['j'],row['k']
        usd,kg=amount(row['v'],1000),amount(row['q'],1000)
        flag='reconciled'
    else:
        if row['period'].strip()!=period or row['classificationCode'].strip()!=hs:
            raise ValueError('Mixed periods or HS versions')
        if (row['flowCode'].strip()!=source or row['aggrLevel'].strip()!='6'
            or row['partner2Code'].strip()!='0' or row['motCode'].strip()!='0'
            or row['customsCode'].strip()!='C00'):
            stats['other_slice']+=1
            return
        i,j,k=row['reporterCode'],row['partnerCode'],row['cmdCode']
        if source=='M':
            i,j=j,i
        usd,kg=amount(row['primaryValue']),amount(row['netWgt'])
        flag='|'.join(row.get(x,'') for x in ('isReported','isAggregate','isNetWgtEstimated'))
    i,j=code(i,3),code(j,3)
    if i==j or i not in allowed or j not in allowed:
        stats['outside_coverage']+=1
        return
    k=code(k,6)
    if usd is None:
        stats['missing_value']+=1
        return
    if not kg:
        stats['no_positive_mass']+=1
    if usd==0:
        stats['reported_zero']+=1
    stats['edges']+=1
    return (i,j,k,usd,kg,flag)


def panel(files,out,source,period,hs,countries):
    if (source not in ('baci','X','M') or not period.isdigit() or len(period) not in (4,6)
        or (len(period)==6 and not 1<=int(period[4:])<=12)
        or (source=='baci' and (len(period)!=4 or hs!='H0'))):
        raise ValueError('Check source, period and HS edition')
    allowed={code(x,3) for x in countries.read_text(encoding='utf-8-sig').splitlines() if x.strip()}
    if '000' in allowed or len(allowed)<2:
        raise ValueError('Supply individual economy codes only')
    out.mkdir(parents=True,exist_ok=False)
    stats=Counter()
    paths=[(f,sha(f)) for f in files]
    db=sqlite3.connect(out/'edges.sqlite')
    try:
        db.execute('CREATE TABLE edge(i TEXT,j TEXT,k TEXT,v REAL,q REAL,flags TEXT,PRIMARY KEY(k,i,j)) WITHOUT ROWID')
        with db:
            for path,_ in paths:
                with path.open(encoding='utf-8-sig',newline='') as f:
                    def records():
                        for row in csv.DictReader(f):
                            stats['input']+=1
                            edge=convert(row,source,period,hs,allowed,stats)
                            if edge:
                                yield edge
                    db.executemany('INSERT INTO edge VALUES(?,?,?,?,?,?)',records())
            if not stats['edges']:
                raise ValueError('No eligible flows')
            db.execute('CREATE INDEX by_destination ON edge(k,j)')
            db.execute('CREATE TABLE origins AS SELECT k,i,sum(v) ov,count(distinct case when v>0 then j end) oc FROM edge GROUP BY k,i')
            db.execute('CREATE TABLE destinations AS SELECT k,j,sum(v) dv,count(distinct case when v>0 then i end) dc FROM edge GROUP BY k,j')
            db.execute('CREATE UNIQUE INDEX oi ON origins(k,i)')
            db.execute('CREATE UNIQUE INDEX dj ON destinations(k,j)')
            db.execute('CREATE VIEW network AS SELECT e.*,ov,oc,dv,dc FROM edge e JOIN origins USING(k,i) JOIN destinations USING(k,j)')
            if db.execute('SELECT count(*) FROM network').fetchone()[0]!=stats['edges']:
                raise ValueError('Join error')
        metadata=dict(period=period,hs=hs,source=source,counts=stats,coverage=sha(countries),
                      files=[[p.name,h] for p,h in paths],currency='USD',mass='kg')
        (out/'audit.json').write_text(json.dumps(metadata,indent=2),encoding='utf8')
        return metadata
    finally:
        db.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',choices=['baci','X','M'])
    p.add_argument('period')
    p.add_argument('hs')
    p.add_argument('countries',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('files',type=Path,nargs='+')
    args=p.parse_args()
    print(panel(**vars(args)))
