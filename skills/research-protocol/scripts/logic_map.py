"""Finite arithmetic grammar and set-level recovery. Inputs contain no observations."""
import argparse
from itertools import combinations, permutations
import json
import os
from pathlib import Path
import re

import sympy as sp
from semantic import key, review, PROMPT

OPS = {'+': lambda a,b: a+b, '-': lambda a,b: a-b,
       '*': lambda a,b: a*b, '/': lambda a,b: a/b}


def evaluate(a, op, b):
    x, y = a['expr'], b['expr']
    u, v = a['unit'], b['unit']
    if op in ('+', '-') and u != v:
        raise ValueError('incompatible units')
    if op == '/' and y.is_nonzero is not True:
        raise ValueError('denominator may be zero')
    unit = u
    if op in ('*', '/'):
        unit = {k: u.get(k,0) + (1 if op == '*' else -1)*v.get(k,0) for k in sorted(set(u)|set(v))}
    return sp.cancel(OPS[op](x,y)), {k:w for k,w in unit.items() if w}


def register(edges, nodes, z, a, op, b):
    # A directed hyperedge stores the exact arithmetic witness.
    edges.append([z, a, op, b])
    if op == '+':
        edges.extend([[a,z,'-',b], [b,z,'-',a]])
    elif op == '-':
        edges.extend([[a,z,'+',b], [b,a,'-',z]])
    elif op == '*':
        for left, right in ((a,b),(b,a)):
            if nodes[right]['expr'].is_nonzero is True:
                edges.append([left,z,'/',right])
    else:
        edges.append([a,z,'*',b])
        if nodes[z]['expr'].is_nonzero is True:
            edges.append([b,a,'/',z])


def paired_inverses(edges):
    """T=A+B and D=A-B imply A=(T+D)/2 and B=(T-D)/2."""
    sums = {frozenset([a,b]): z for z,a,op,b in edges if op == '+'}
    for d,a,op,b in list(edges):
        t = sums.get(frozenset([a,b]))
        if op == '-' and t and d != t:
            for edge in ([a,t,'half_sum',d], [b,t,'half_diff',d]):
                if edge not in edges:
                    edges.append(edge)


def closure(seed, edges):
    known = set(seed)
    trace = []
    while True:
        before = len(known)
        for i, (z,a,op,b) in enumerate(edges):
            if z not in known and {a,b} <= known:
                known.add(z)
                trace.append(i)
        if len(known) == before:
            return known, trace


def states(seed, edges, limit):
    reachable, _ = closure(seed, edges)
    accepted, tested = [], 0
    best = None
    for size in range(1, len(seed)+1):
        for group in combinations(sorted(reachable), size):
            if tested == limit:
                return accepted, tested, False, best
            tested += 1
            known, trace = closure(group, edges)
            if set(seed) <= known:
                accepted.append(dict(variables=group, recovery=trace))
                if best is None:
                    best = size
    return accepted, tested, True, best


def links(groups):
    # A legal substitution may replace several variables jointly.
    # Store one-step neighbours plus a compressed all-pairs certificate.
    index = {}
    for i, group in enumerate(groups):
        s = frozenset(group['variables'])
        index[s] = i
    pairs = set()
    buckets = {}
    for s, i in index.items():
        for v in s:
            rest = s - {v}
            if rest in index:
                pairs.add((i,index[rest]))
            for j in buckets.setdefault(rest, []):
                pairs.add((i,j))
                pairs.add((j,i))
            buckets[rest].append(i)
    return sorted(pairs)


def build(config, mode, cache, reviewer=review):
    nodes, edges, log, seen = {}, [], [], {}
    for k in ('depth','state_budget','budget'):
        if type(config[k]) is not int or config[k] < 1:
            raise ValueError(k)
    if not config['context'].strip() or not config['variables'] or not set(config['operators']) <= OPS.keys():
        raise ValueError('Check grammar and scope')

    def add(i, name, expr, unit, level, origin):
        if i in nodes or not re.fullmatch('[A-Za-z][A-Za-z0-9_]*', i):
            raise ValueError('Duplicate or invalid variable ID')
        nodes[i] = dict(name=name, expr=expr, unit=unit, level=level, origin=origin,
                        domain='positive' if expr.is_positive else 'nonzero' if expr.is_nonzero else 'real')
        seen[expr] = i

    for i,(name,unit,domain) in config['variables'].items():
        if domain not in ('positive','nonzero','real') or not isinstance(unit,dict) or any(
                type(x) is not int or not x for x in unit.values()):
            raise ValueError('Invalid domain or units')
        add(i,name,sp.Symbol(i, **{domain:True}),unit,0,'given')
    for z,name,a,op,b in config['identities']:
        expr, unit = evaluate(nodes[a],op,nodes[b])
        add(z,name,expr,unit,0,'assumed identity')
        register(edges,nodes,z,a,op,b)
    seed = list(nodes)
    total = 0
    stop = 'depth'
    for level in range(1, config['depth']+1):
        start = len(nodes)
        for a,b in permutations(sorted(nodes),2):
            if max(nodes[a]['level'], nodes[b]['level']) != level-1:
                continue
            for op in config['operators']:
                if op in ('+','*') and a>b:
                    continue
                if total >= config['budget']:
                    stop = 'budget'
                    break
                total += 1
                row = dict(formula=[a,op,b],level=level)
                log.append(row)
                try:
                    expr,unit = evaluate(nodes[a],op,nodes[b])
                except ValueError as exc:
                    row['reject'] = str(exc)
                    continue
                if expr.is_number:
                    row['reject'] = 'constant'
                    continue
                if expr in seen:
                    z = seen[expr]
                    row['equivalent'] = z
                    # Same exact expression under one scope, no new semantic label.
                    if nodes[z]['unit'] == unit and [z,a,op,b] not in edges:
                        register(edges,nodes,z,a,op,b)
                    continue
                info = {i:{k:nodes[i][k] for k in ('name','unit','domain','definition') if k in nodes[i]} for i in (a,b)}
                payload = dict(context=config['context'],formula=[a,op,b],inputs=info,unit=unit)
                row['payload'] = payload
                result = reviewer(payload,mode,cache)
                row['review'] = result
                if result['verdict'] != 'valid':
                    continue
                z = ('u' if a=='p' and b=='c' and op=='-' else 'm') if mode=='fixture' else 'gen'+key(payload)[:12]
                add(z,result['name'],expr,unit,level,'fixture' if mode=='fixture' else 'provisional')
                nodes[z]['definition'] = result['definition'] + ' | ' + result['conditions']
                row['added'] = z
                register(edges,nodes,z,a,op,b)
            if stop == 'budget':
                break
        if stop == 'budget':
            break
        if len(nodes) == start:
            stop = 'no additions'
            break
    paired_inverses(edges)
    groups, tested, full, best = states(seed,edges,config['state_budget'])
    return dict(config=config,mode=mode,prompt_hash=key(PROMPT),seed=seed,variables=nodes,
                relations=edges,corpus=log,stop=stop,states=groups,transitions=links(groups),
                tested=tested,enumeration_complete=full,smallest_found=best)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('config',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--mode',choices=['fixture','queue','api'],required=True)
    args = cli.parse_args()
    config = json.loads(args.config.read_text(encoding='utf8'))
    if args.mode == 'fixture' and config != json.loads((Path(__file__).resolve().parents[1] /
                                                        'examples/firm.json').read_text(encoding='utf8')):
        cli.error('Fixture mode is only for the packaged synthetic firm')
    args.out.mkdir(parents=True,exist_ok=True)
    dest = args.out/'map.json'
    if dest.exists():
        cli.error('Use a fresh output directory')
    data = build(config,args.mode,args.out)
    if args.mode == 'api':
        data['model'] = os.environ['LOGIC_MODEL']
        data['endpoint_hash'] = key(os.environ['LOGIC_API_URL'])
    with dest.open('x',encoding='utf8') as out:
        json.dump(data,out,default=str,ensure_ascii=False,indent=2)
    print({k:data[k] for k in ('mode','stop','tested','enumeration_complete','smallest_found')})
    print('Variables, states, transitions:',*(len(data[k]) for k in ('variables','states','transitions')))


if __name__ == '__main__':
    main()
