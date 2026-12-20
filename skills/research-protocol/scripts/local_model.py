"""Offline typed relation ranking. Standard library only, fixed-order SGD."""
import csv
import json
import math
from pathlib import Path
import random
from semantic import key


def unit(text):
    num,*den=text.split('/')
    result={}
    for i,part in enumerate([num,*den]):
        for symbol in part.split('*'):
            if symbol!='1':
                result[symbol]=result.get(symbol,0)+(1 if i==0 else -1)
    return {k:v for k,v in result.items() if v}


def read_graph(folder):
    def rows(name):
        with (folder/(name+'.csv')).open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))
    ops = json.loads((folder/'operators.json').read_text(encoding='utf8'))
    if not ops or not set(ops) <= set('+-*/'):
        raise ValueError('Invalid grammar')
    variables = {}
    for v in rows('variables'):
        if not all(v[k].strip() for k in ('id','role','unit','domain')) or v['id'] in variables:
            raise ValueError('Invalid node')
        variables[v['id']] = v
    data, seen = [], {}
    for file, label in [('relations',1),('negative_samples',0)]:
        for r in rows(file):
            ids = [r[k] for k in ('left','right','out')]
            a,b,z = [variables[i] for i in ids]
            if (r['op'] not in ops or not all(r[k].strip() for k in ('basis','family','group'))
                    or len({a['domain'],b['domain'],z['domain']}) != 1):
                raise ValueError('Invalid relation')
            signature = (r['left'],r['op'],r['right'],r['out'])
            if signature in seen:
                raise ValueError('Duplicate or conflicting label')
            seen[signature] = label
            units=[unit(x['unit']) for x in (a,b,z)]
            l,h,out=units
            expected = l if r['op'] in '+-' else {k:l.get(k,0)+(1 if r['op']=='*' else -1)*h.get(k,0)
                                                    for k in set(l)|set(h)}
            if label and ((r['op'] in '+-' and l!=h) or {k:v for k,v in expected.items() if v}!=out):
                raise ValueError('Positive label has incompatible units')
            data.append(dict(**r,label=label,domain=a['domain'],roles=[x['role'] for x in (a,b,z)],units=units))
    if set(seen.values()) != {0,1}:
        raise ValueError('Both verified relations and explicit negative examples required')
    return dict(variables=variables, operators=ops, rows=data)


def partition(rows, kind, value):
    # Expand exclusions to all members of each registered equivalence group.
    if kind not in ('group','domain','family','variable'):
        raise ValueError('Unknown split')
    def match(r):
        return value in (r['left'],r['right'],r['out']) if kind=='variable' else r[kind]==value
    blocked = {r['group'] for r in rows if match(r)}
    train = [r for r in rows if r['group'] not in blocked]
    test = [r for r in rows if match(r)]
    if not train or not test:
        raise ValueError('Empty fold')
    return train,test


def features(a,op,b,z,neighbors):
    # No domain name, item ID, answer ID, evidence text or target outcomes.
    return ['bias','o:'+op,'z:'+z,'ao:'+a+op,'ob:'+op+b,'az:'+a+':'+z,
            'bz:'+b+':'+z,'oz:'+op+z,'aoz:'+a+op+z,'obz:'+op+b+':'+z,
            'edge:'+json.dumps([a,op,b,z])] + [
            side+':'+op+':'+z+':'+tag for role,side in [(a,'L'),(b,'R')]
            for tag in neighbors.get(role,[])]


def prob(weights, xs):
    return 1/(1+math.exp(-max(-50,min(50,sum(weights.get(x,0.) for x in xs)))))


def fit(rows, seed=73, epochs=40):
    if not rows or {r['label'] for r in rows}!={0,1} or epochs<1:
        raise ValueError('Training needs both classes and positive epochs')
    neighbors = {}
    for r in rows:
        if r['label']:
            a,b,z = r['roles']
            for role,tag in ((a,'L'+r['op']),(b,'R'+r['op']),(z,'Z'+r['op'])):
                neighbors.setdefault(role,set()).add(tag)
    neighbors = {k:sorted(v) for k,v in neighbors.items()}
    outputs = sorted({r['roles'][2] for r in rows if r['label']})
    support = []
    for r in rows:
        if r['label']:
            a,b,z = r['roles']
            for entry in ([a,r['op'],b,z,*r['units']], [b,r['op'],a,z,r['units'][1],r['units'][0],r['units'][2]]):
                if entry not in support:
                    support.append(entry)
                if r['op'] not in '+*':
                    break
    train = []
    for r in rows:
        a,b,z = r['roles']
        train.append((features(a,r['op'],b,z,neighbors),r['label']))
    rng = random.Random(seed)
    weights = {}
    for epoch in range(epochs):
        rng.shuffle(train)
        for xs,y in train:
            delta = .06*(y-prob(weights,xs))
            for x in xs:
                weights[x] = weights.get(x,0.) + delta
    return dict(seed=seed,epochs=epochs,training_hash=key(rows),outputs=outputs,
                neighbors=neighbors,weights=weights,support=support)


def rank(model,a,op,b):
    return sorted([(prob(model['weights'],features(a,op,b,z,model['neighbors'])),z)
                   for z in model['outputs']],reverse=True)


def score(model,test):
    hits = covered = tp = fp = tn = fn = unknown = 0
    for r in test:
        a,b,z = r['roles']
        scores=rank(model,a,r['op'],b)
        if r['label']:
            hits += scores[0][1]==z
        if z not in model['outputs']:
            unknown += 1
            continue
        covered += 1
        pred = next(p for p,name in scores if name==z)>=.5
        tp += pred and r['label']==1
        fp += pred and r['label']==0
        tn += not pred and r['label']==0
        fn += not pred and r['label']==1
    return dict(n=len(test),covered=covered,unknown=unknown,correct_top1=hits,
                positives=sum(r['label'] for r in test),tp=tp,fp=fp,tn=tn,fn=fn)


def reviewer(model, roles, cutoff=.8, gap=.05):
    # Predicted role travels to the next layer only inside the provisional map.
    assigned = dict(roles)
    def check(payload,mode,folder):
        i,op,j = payload['formula']
        a,b = assigned[i],assigned[j]
        scores = rank(model,a,op,b)
        units = [payload['inputs'][i]['unit'],payload['inputs'][j]['unit'],payload['unit']]
        eligible = []
        for score,z in scores:
            pool = [x for x in model['support'] if x[1]==op and x[3]==z and x[4:]==units]
            if any(x[0]==a for x in pool) and any(x[2]==b for x in pool):
                eligible.append((score,z))
        best,z = eligible[0] if eligible else (0.,'unresolved')
        margin = best-(eligible[1][0] if len(eligible)>1 else 0)
        ok = best>=cutoff and margin>=gap
        if ok:
            assigned['gen'+key(payload)[:12]]=z
        return dict(verdict='valid' if ok else 'uncertain', name=z, scores=scores, eligible=eligible,
                    definition='Proposed role '+z,conditions='Verify scope and units independently',
                    basis='local ranking only',counterexample='Mismatched populations')
    return check
