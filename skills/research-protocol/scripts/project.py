"""Create a private working record and preserve each protocol snapshot."""
import argparse
import hashlib
import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "SOURCES.md": "# Sources\n\nID | version, path and locator | hash | availability and rights | reproduction status\n",
    "DECISIONS.md": "# Decisions\n\nDate | protocol | author or analyst | change and reason | outcomes already seen\n",
    "STATUS.md": "# Planned\n\nNext: inventory originals and record prior exposure in SOURCES.md.\nCompleted: none.\nLast verified run: none.\nBlockers: assess inputs.\n",
    "EVIDENCE.md": "# Evidence\n\nFinding ID | claim and scope | run, protocol and locator | counterevidence | verification\n",
    "HANDOFF.md": "# Research report (pending)\n\n## Question and prior knowledge\n\n## Results with evidence IDs\n\n## Interpretation and alternatives\n\n## Failed tests and boundaries\n\n## Reproduction and unresolved decisions\n\n## Candidate implications for the author\n",
}


def in_checkout(work):
    # A linked worktree has a .git file and a repository has .git/HEAD. A stray .git folder has neither.
    marks = [p / '.git' for p in (work, *work.parents)]
    return work == ROOT or ROOT in work.parents or any(m.is_file() or (m / 'HEAD').exists() for m in marks)


def start(work, plan):
    if in_checkout(work):
        raise ValueError('Choose a private location outside the checkout')
    content = (ROOT / 'plans' / (plan + '.md')).read_bytes()
    if plan == 'logic-map':
        content += b'\n\n' + (ROOT / 'plans' / 'manufacturing.md').read_bytes()
    work.mkdir(parents=True, exist_ok=False)
    if plan in ('logic-map','trade-map'):
        for arm in ('A','B'):
            folder = 'trade-knowledge' if plan=='trade-map' else 'knowledge'
            shutil.copytree(ROOT / folder, work / 'knowledge' / arm)
        (work / 'DESIGN.json').write_bytes((ROOT / 'examples' / ('trade-design.json' if plan=='trade-map' else 'design.json')).read_bytes())
        results = 'PRIMARY_RESULTS' if plan=='trade-map' else 'N_RESULTS'
        for name in ('KEY', 'SPLITS', 'ENDPOINTS', 'SELECTION', 'ADJUDICATION', results, 'TRANSFER'):
            (work / (name+'.md')).write_text('# '+name+'\n\nTODO\n', encoding='utf8')
    (work / 'PROTOCOL.md').write_bytes(content)
    for name, body in FILES.items():
        (work / name).write_text(body, encoding='utf8')
    for name in ('runs', 'locks'):
        (work / name).mkdir()


def inspect(work, lock=False):
    data = (work / 'PROTOCOL.md').read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    versions = sorted((work / 'locks').glob('*.md'))
    for i, path in enumerate(versions, 1):
        expected = f'{i:06d}-' + hashlib.sha256(path.read_bytes()).hexdigest() + '.md'
        if path.name != expected:
            raise ValueError('Snapshot mismatch: ' + path.name)
    if versions and data == versions[-1].read_bytes():
        return 'Current snapshot ' + versions[-1].name
    if not lock:
        return 'Unfrozen changes' if versions else 'No snapshot'
    if not data.strip() or 'TODO' in data.decode('utf8').upper():
        raise ValueError('Complete the plan or document a scoped deferral')
    path = work / 'locks' / f'{len(versions)+1:06d}-{digest}.md'
    with path.open('xb') as out:
        out.write(data)
    return 'Saved local snapshot ' + path.name


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('init', 'status', 'lock'))
    p.add_argument('work', type=Path)
    p.add_argument('--plan', choices=('general', 'logic-map','trade-map'), default='general')
    args = p.parse_args()
    work = args.work.resolve()
    if args.action == 'init':
        start(work, args.plan)
    print(inspect(work, args.action == 'lock'))
    print((work / 'STATUS.md').read_text(encoding='utf8'))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
