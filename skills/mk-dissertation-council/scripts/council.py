"""Private, local record keeper for a simulated World Economy council."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / 'references/roster.tsv'
with REG.open(encoding='utf8') as f:
    seats = {r['id']: r for r in csv.DictReader(f, delimiter='\t')}
active = set(seats) - {'P06'}
choices = ('READY', 'MINOR', 'MAJOR', 'REBUILD', 'NOT_READY')
default = 'R01,M01,I01,I04,P01,X03'
fields = {
    'read': 'claim line quote inference keep question initial',
    'debate': 'peer objection evidence test',
    'vote': 'decision reason response'
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    with path.open('x', encoding='utf8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def voters(ids):
    return [i for i in ids if not i.startswith('X')]


def form(stage, i, scope):
    keys = fields[stage].split()
    if stage == 'read' and i.startswith('X'):
        keys.remove('initial')
    return dict.fromkeys(['id','session','record'] + keys, '') | {'id': i}


def prepare(folder, source, panel=default, scope='extract'):
    ids = sorted(active) if panel == 'all' else panel.split(',')
    require(set(ids) <= active and len(set(ids)) == len(ids), 'unknown, inactive or duplicate seat')
    require('R01' in ids and len(voters(ids)) >= 3, 'include chair and two other voting seats')
    require(scope in ('full', 'extract'), 'scope')
    require(ROOT not in folder.resolve().parents, 'use private storage outside skill')
    body = source.read_text(encoding='utf8')
    require(body.strip(), 'empty text')
    folder.mkdir(mode=0o700, parents=True)
    paper = folder/'source.txt'
    paper.write_text(body, encoding='utf8')
    write(folder/'plan.json', dict(ids=ids, scope=scope, source=digest(paper), roster=digest(REG)))
    for i in ids:
        write(folder/f'{i}.packet.json', dict(scope=scope, source=digest(paper),
              assignment=seats[i]['assignment'], form=form('read',i,scope),
              instructions=(ROOT/'agents/reader.md').read_text(encoding='utf8')))
    return digest(folder/'plan.json')


def seal(folder, stage, receipt):
    plan = load(folder/'plan.json')
    paper = folder/'source.txt'
    require(digest(REG)==plan['roster'] and digest(paper)==plan['source'], 'changed source or roster')
    prev = folder/'plan.json'
    sessions = set()
    lines = paper.read_text(encoding='utf8').splitlines()
    ids, scope = plan['ids'], plan['scope']
    for step in fields:
        p = folder/(step+'.sealed.json')
        if step == stage:
            break
        obj = load(p)
        require(obj['parent']==digest(prev), 'broken chain')
        sessions.update(r['session'] for r in obj['rows'].values())
        prev = p
    require(digest(prev)==receipt, 'wrong previous receipt')
    rows = {}
    options = choices if scope=='full' else ('KEEP','REVISE','UNRESOLVED')
    for i in (voters(ids) if stage=='vote' else ids):
        r = load(folder/f'{i}.{stage}.json')
        require(set(r)==set(form(stage,i,scope)) and r['id']==i, f'{i} invalid fields')
        require(all(isinstance(v,str) and v.strip() for v in r.values()), f'{i} missing text')
        require(r['session'].strip()==r['session'] and r['session'] not in sessions, 'session reused')
        sessions.add(r['session'])
        if stage=='read':
            n = int(r['line'])
            require(1<=n<=len(lines) and r['quote'] in lines[n-1], 'unlocated quote')
            if i in voters(ids):
                require(r['initial'] in options, 'initial')
        elif stage=='debate':
            require(r['peer'] in ids and r['peer']!=i, 'peer')
        else:
            require(r['decision'] in options, 'decision')
        rows[i] = r
    output = dict(parent=receipt, scope=scope, rows=rows)
    if stage=='vote':
        counts = Counter(r['decision'] for r in rows.values())
        top, total = counts.most_common(1)[0]
        output.update(tally=dict(counts), simulated_advice=top if total*2>len(rows) else 'DIVIDED',
                      mandate='advisory only, independence requires host verification')
    write(p, output)
    return digest(p)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action',required=True)
    init = sub.add_parser('prepare')
    init.add_argument('source',type=Path)
    init.add_argument('folder',type=Path)
    init.add_argument('--panel',default=default)
    init.add_argument('--scope',choices=['full','extract'],default='extract')
    for key in fields:
        cmd = sub.add_parser(key)
        cmd.add_argument('folder',type=Path)
        cmd.add_argument('receipt')
    args = parser.parse_args()
    if args.action=='prepare':
        print(prepare(args.folder,args.source,args.panel,args.scope))
    else:
        print(seal(args.folder,args.action,args.receipt))


if __name__=='__main__':
    main()
