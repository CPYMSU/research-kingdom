"""Custodian CLI. Only semantic.ask sends data. Never send this file to the model."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import sys

import logic_map
import local_model
import offline
import semantic
import project

# Closed vocabulary. A private data steward must verify units and coverage first.
FIELDS = {
    'T': {
        'v': ('edge value','usd'), 'q': ('edge net mass','kg'),
        'ov': ('origin total value','usd'), 'dv': ('destination total value','usd'),
        'oc': ('positive outbound links','links'), 'dc': ('positive inbound links','links')
    },
    'N': {
        'ship': ('nominal shipments', 'usd'),
        'price': ('shipment price index with fixed reference year', 'index'),
        'jobs': ('total employment', 'people'),
        'staff': ('production workers', 'people'),
        'time': ('production worker hours', 'hours'),
        'pay': ('total payroll', 'usd'),
        'wages': ('production worker payroll', 'usd'),
        'inputs': ('nominal materials cost', 'usd'),
        'capex': ('nominal capital expenditure', 'usd'),
        'stock': ('real capital stock at constant prices', 'base_usd'),
    },
    'B': {
        'volume': ('sectoral real output index', 'index'),
        'time': ('hours worked by all persons', 'hours'),
        'jobs': ('employment of all persons', 'people'),
        'comp': ('current labor compensation', 'usd'),
        'sales': ('current dollar sectoral output', 'usd'),
    }
}
UNITS = {'kg':{'kg':1},'links':{'link':1},'usd': {'USD':1}, 'index': {}, 'people': {'person':1}, 'hours': {'hour':1},
         'base_usd': {'constantUSD':1}}
STAGES = ('A','B')
FILES = ('PROTOCOL.md','DESIGN.json','SOURCES.md','KEY.md','SPLITS.md','ENDPOINTS.md')
CODE = ('blind_study.py','logic_map.py','semantic.py','project.py','local_model.py','offline.py','trade_panel.py','trade_events.py')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, obj):
    with path.open('x', encoding='utf8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,default=str)


def packet(spec):
    if set(spec) != {'source','fields','seed','depth','budget','state_budget'}:
        raise ValueError('Unexpected design fields')
    catalog = FIELDS[spec['source']]
    fields = spec['fields']
    if not isinstance(fields,list) or not 2 <= len(fields) == len(set(fields)) or not set(fields) <= catalog.keys():
        raise ValueError('Invalid fields')
    for k in ('seed','depth','budget','state_budget'):
        if type(spec[k]) is not int or spec[k] < 1:
            raise ValueError(k)
    names = sorted(fields)
    random.Random(spec['seed']).shuffle(names)
    aliases = {f'v{i:02}':n for i,n in enumerate(names,1)}
    # Domain is a predeclared positive-support scenario, not a claim about all rows.
    variables = {i:[catalog[n][0], UNITS[catalog[n][1]], 'positive'] for i,n in aliases.items()}
    if spec['source']=='T':
        return dict(context='Directed observations, one item and period. Positive support only. Totals use the same reporting universe.',
                    variables=variables,identities=[],operators=['+','-','*','/'],
                    **{k:spec[k] for k in ('depth','budget','state_budget')}),aliases
    return dict(context='One manufacturing industry and calendar year. Common coverage unless a subgroup is stated. Positive domain only. Respect price bases and population coverage.',
                variables=variables, identities=[], operators=['+','-','*','/'],
                **{k:spec[k] for k in ('depth','budget','state_budget')}), aliases


def inputs(root):
    if not project.inspect(root).startswith('Current snapshot'):
        raise ValueError('Lock the current protocol first')
    for name in FILES:
        data = (root/name).read_text(encoding='utf8').strip()
        if not data or 'TODO' in data.upper() or data == project.FILES.get(name,'').strip():
            raise ValueError('Incomplete '+name)
    design = read(root/'DESIGN.json')
    src='T' if (root/'PRIMARY_RESULTS.md').exists() else 'N'
    if set(design)!=set(STAGES) or any(design[k]['source']!=src for k in STAGES):
        raise ValueError('Use only the locked primary source for both arms')
    if src=='T' and any(set(design[k]['fields'])!=set(list(FIELDS['T'])[:4 if k=='A' else 6]) for k in STAGES):
        raise ValueError('Keep symmetric input sets')
    graphs = {arm:semantic.key(local_model.read_graph(root/'knowledge'/arm)) for arm in STAGES}
    return dict(knowledge=graphs,files={k:digest(root/k) for k in FILES},
                code={k:digest(Path(__file__).parent/k) for k in CODE},
                protocol=project.inspect(root),prompt=semantic.key(semantic.PROMPT),
                packets={k:packet(design[k])[0] for k in STAGES})


def prepare(root):
    info = inputs(root)
    folder = root/'blind'
    folder.mkdir()
    for k in STAGES:
        (folder/k).mkdir()
        save(folder/k/'packet.json',info['packets'][k])
    save(folder/'commit.json',info)
    return digest(folder/'commit.json')


def verify(root):
    folder = root/'blind'
    info = inputs(root)
    if info != read(folder/'commit.json'):
        raise ValueError('Changed commitment')
    for k in STAGES:
        if read(folder/k/'packet.json') != info['packets'][k]:
            raise ValueError('Modified packet')
    return digest(folder/'commit.json')


def run(root, arm, live=False):
    token = verify(root)
    folder = root/'blind'/arm
    cfg = read(folder/'packet.json')
    if not live:
        data = logic_map.build(cfg,'queue',None)
        save(folder/'pending.json',[r['payload'] for r in data['corpus'] if 'payload' in r])
        return 'Offline first-layer queue only'
    if (root/'PRIMARY_RESULTS.md').exists():
        raise ValueError('Trade study is local only')
    if not (root/'blind'/'candidates.json').exists():
        raise ValueError('Freeze local candidates before an API comparison')
    freeze(root,'candidates')
    folder=folder/'api-comparison'
    folder.mkdir(exist_ok=True)
    meta = dict(commit=token,model=os.environ['LOGIC_MODEL'],endpoint=semantic.key(os.environ['LOGIC_API_URL']))
    if (folder/'map.json').exists():
        raise ValueError('Finished arm')
    cache = folder/'cache'
    if (folder/'session.json').exists():
        if read(folder/'session.json') != meta:
            raise ValueError('Different model or session')
    else:
        cache.mkdir()
        save(folder/'session.json',meta)
    def audit_review(payload, mode, directory):
        # Preserve the exact semantic request and its outcome without credentials.
        record = dict(payload=payload, commit=meta['commit'])
        try:
            result = semantic.review(payload,mode,directory)
            record['verdict'] = result['verdict']
            return result
        except Exception as exc:
            record['error'] = type(exc).__name__
            raise
        finally:
            with (folder/'requests.jsonl').open('a',encoding='utf8') as log:
                log.write(json.dumps(record,ensure_ascii=False)+'\n')
    result = logic_map.build(cfg,'api',cache,audit_review)
    if verify(root)!=token:
        raise ValueError('Changed during run')
    result['session'] = meta
    save(folder/'map.json',result)
    return 'Provisional map saved'


# Fixed input roles only. No output names or proposed economic findings.
ROLES = dict(v='part',q='mass',ov='total',dv='total',oc='count',dc='count',
             ship='shipments', price='price_index', jobs='staff', staff='production_staff',
             time='production_hours',pay='payroll',wages='production_payroll',
             inputs='materials',capex='investment',stock='capital')


def replay(root,arm,token):
    spec=read(root/'DESIGN.json')[arm]
    cfg,aliases=packet(spec)
    graph=local_model.read_graph(root/'knowledge'/arm)
    if set(cfg['operators'])-graph['operators'].keys():
        raise ValueError('Check operator dictionary')
    model=local_model.fit(graph['rows'],seed=spec['seed'])
    case=dict(config=cfg,roles={k:ROLES[v] for k,v in aliases.items()})
    data=offline.discover(model,case)
    offline.validate(data)
    if verify(root)!=token:
        raise ValueError('Changed during run')
    data['session']=dict(commit=token,knowledge=semantic.key(graph),model=semantic.key(model))
    return model,data


def local_run(root,arm):
    folder=root/'blind'/arm
    model,data=replay(root,arm,verify(root))
    save(folder/'weights.json',model)
    save(folder/'map.json',data)
    return 'Provisional local map saved'


def freeze(root, phase):
    token = verify(root)
    folder = root/'blind'
    if phase not in ('candidates','external'):
        raise ValueError('Unknown stage')
    files = {}
    for k in STAGES:
        path = folder/k/'map.json'
        data = read(path)
        weights=read(path.parent/'weights.json')
        if (data['mode']!='local' or data['session']['commit']!=token or
                data['session']['model']!=semantic.key(weights) or
                data['config']!=read(folder/k/'packet.json') or
                not any('review' in row for row in data['corpus'])):
            raise ValueError('Missing local review or changed weights')
        expected, regenerated=replay(root,k,token)
        if weights!=expected or data!=regenerated:
            raise ValueError('Local replay mismatch')
        offline.validate(data)
        files[k] = digest(path)
        files[k+'-weights'] = digest(path.parent/'weights.json')
    for name in ('SELECTION.md','ADJUDICATION.md'):
        content = (root/name).read_text(encoding='utf8').strip()
        if not content or 'TODO' in content.upper():
            raise ValueError('Incomplete '+name)
        files[name] = digest(root/name)
    first = folder/'candidates.json'
    if first.exists():
        if read(first)!=files:
            raise ValueError('Candidate records changed')
    elif phase=='candidates':
        save(first,files)
    else:
        raise ValueError('Freeze candidates before outcome evaluation')
    if phase=='candidates':
        return digest(first)
    second = folder/'external.json'
    manifest = dict(candidates=digest(first))
    primary='PRIMARY_RESULTS.md' if (root/'PRIMARY_RESULTS.md').exists() else 'N_RESULTS.md'
    for name in (primary,'TRANSFER.md'):
        content = (root/name).read_text(encoding='utf8').strip()
        if not content or 'TODO' in content.upper():
            raise ValueError('Incomplete '+name)
        manifest[name]=digest(root/name)
    if second.exists():
        if read(second)!=manifest:
            raise ValueError('Changed external mapping or primary results')
    else:
        save(second,manifest)
    return digest(second)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('step',choices=['prepare','verify','queue','run','local','candidates','external'])
    p.add_argument('work',type=Path)
    p.add_argument('--arm',choices=STAGES)
    p.add_argument('--live',action='store_true')
    a=p.parse_args()
    root=a.work.resolve()
    try:
        if a.step=='local':
            if not a.arm or a.live:
                p.error('Specify --arm A or --arm B without --live')
            print(local_run(root,a.arm))
        elif a.step in ('queue','run'):
            if not a.arm or a.live != (a.step=='run'):
                p.error('Use queue --arm A or run --arm A --live')
            print(run(root,a.arm,a.live))
        elif a.step in ('candidates','external'):
            print(freeze(root,a.step))
        else:
            print(prepare(root) if a.step=='prepare' else verify(root))
    except (ValueError,OSError,KeyError,TypeError) as err:
        sys.exit(str(err))
