"""One CLI for local map construction, training, discovery, checks and export."""
import argparse
from html import escape
import json
from pathlib import Path
import platform
import sys
import sympy
import local_model as lm
import logic_map
from semantic import key


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path,data):
    with path.open('x',encoding='utf8') as f:
        json.dump(data,f,sort_keys=True,ensure_ascii=False,default=str,indent=2)


def discover(model,case):
    cfg,roles=case['config'],case['roles']
    if cfg['identities'] or set(roles)!=set(cfg['variables']):
        raise ValueError('Supply primitive roles only, without identities')
    if set(cfg['operators']) - set(model.get('operators',logic_map.OPS)):
        raise ValueError('Operator outside the trained grammar')
    data=logic_map.build(cfg,'local',None,lm.reviewer(model,roles))
    data.pop('prompt_hash')
    data['model_hash']=key(model)
    data['roles']=roles
    return json.loads(json.dumps(data,default=str))


def validate(data):
    nodes=data['variables']
    if not set(data['seed']) <= set(nodes):
        raise ValueError('Invalid seed')
    if logic_map.closure(data['seed'],data['relations'])[0]!=set(nodes):
        raise ValueError('Forward closure failed')
    for state in data['states']:
        known=set(state['variables'])
        for idx in state['recovery']:
            z,a,_,b=data['relations'][idx]
            if not {a,b} <= known:
                raise ValueError('Invalid proof order')
            known.add(z)
        if not set(data['seed'])<=known:
            raise ValueError('Missing inverse')
    return len(data['states'])


def benchmark(graph):
    rows=graph['rows']
    report=[]
    for kind in ('group','variable','domain','family'):
        names = sorted(graph['variables'] if kind=='variable' else {r[kind] for r in rows})
        for name in names:
            try:
                train,test=lm.partition(rows,kind,name)
            except ValueError:
                report.append(dict(split=kind,value=name,status='empty fold'))
                continue
            for seed in (19,73,107):
                m=lm.fit(train,seed,epochs=12)
                report.append(dict(split=kind,value=name,seed=seed,training_hash=m['training_hash'],
                                   **lm.score(m,test)))
    return report


def render(data,path):
    rows=[]
    for v,node in data['variables'].items():
        rows.append('<details><summary>'+escape(str(node['level'])+' · '+v+' · '+node['name'])+
                    '</summary><pre>'+escape(str(node['expr']))+'</pre><ul>'+
                    ''.join('<li>'+escape(f'{a} {op} {b} → {z}')+'</li>'
                            for z,a,op,b in data['relations'] if z==v)+'</ul></details>')
    with path.open('x',encoding='utf8') as f:
        f.write('<!doctype html><meta charset="utf-8"><title>Variable map</title>'
                '<style>body{font:16px system-ui;max-width:850px;margin:auto}details{padding:10px;border-bottom:1px solid #ccc}summary{cursor:pointer;color:#135761}</style>'
                '<h1>Candidate map</h1><p>Expand a node for its expression and witnesses.</p>'+''.join(rows))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['build','train','discover','validate','benchmark','visualize','all'])
    parser.add_argument('out',type=Path)
    root=Path(__file__).resolve().parents[1]
    parser.add_argument('--knowledge',type=Path,default=root/'knowledge')
    parser.add_argument('--case',type=Path,default=root/'examples/local.json')
    parser.add_argument('--seed',type=int,default=73)
    args=parser.parse_args()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    graph=out/'semantic_map.json'
    model=out/'model.json'
    result=out/'map.json'
    if args.action=='all' and any(out.iterdir()):
        raise ValueError('Use an empty output folder')
    actions=['build','train','discover','validate','benchmark','visualize'] if args.action=='all' else [args.action]
    for action in actions:
        if action=='build':
            write(graph,lm.read_graph(args.knowledge))
        if action=='train':
            learned=lm.fit(load(graph)['rows'],args.seed)
            learned['operators']=load(graph)['operators']
            write(model,learned)
        if action=='discover':
            write(result,discover(load(model),load(args.case)))
        if action=='validate':
            actual=load(result)
            if key(actual)!=key(discover(load(model),load(args.case))):
                raise ValueError('Replay mismatch')
            print('Recovery witnesses checked:',validate(actual))
        if action=='benchmark':
            write(out/'benchmark.json',benchmark(load(graph)))
        if action=='visualize':
            render(load(result),out/'map.html')
    if args.action=='all':
        write(out/'manifest.json',dict(python=platform.python_version(),sympy=sympy.__version__,
              seed=args.seed,case=key(load(args.case)),files={p.name:key(p.read_text(encoding='utf8'))
              for p in sorted(out.iterdir()) if p.is_file()},
              code={p.name:key(p.read_text(encoding='utf8')) for p in Path(__file__).parent.glob('*.py')}))


if __name__=='__main__':
    main()
