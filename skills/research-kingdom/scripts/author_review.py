"""Bind contextual review to two private UTF-8 paragraph inventories. No model calls."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re
import unicodedata

CUES = {
    'dialogue': r'\bas an ai\b|regenerate response|my (?:last )?knowledge (?:cutoff|update)|here (?:is|are) (?:your|a|the) (?:revised|possible|polished)|let me know if|作[為为]一[個个名]?\s*(?:AI|人工智能)|以下是.*(?:修改|修訂|润色|潤色)|重新生成回[答覆复]|как языковая модель',
    'review': r'\b(?:the reviewer|the editor|your manuscript|we thank the reviewer|revision opinions)\b|[審审]稿[人者]|建[議议]作者|рецензент',
    'inference': r'cannot (?:establish|prove|rule out|infer|conclude)|does not (?:necessarily |by itself )?(?:imply|establish|prove)|further research|interpret\w* with caution|insufficient evidence|(?:無法|无法|不能|不足以)(?:排除|證明|证明|推斷|推断)|有待.{0,8}研究|[謹谨]慎解[讀读]|не позволяет|нельзя исключить',
    'access': r'(?:do not|don.t) have access|data (?:are|were) unavailable|lack of (?:relevant )?data|未提供|無法存取|无法访问|缺[少乏].{0,8}(?:資料|數據|数据)',
}


def inventory(path):
    raw = Path(path).read_bytes()
    lines = [s.strip() for s in raw.decode('utf-8-sig').splitlines() if s.strip()]
    if not lines:
        raise ValueError('Empty inventory')
    return hashlib.sha256(raw).hexdigest(), lines


def plan(source, final):
    old, a = inventory(source)
    new, b = inventory(final)
    items = {}
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != 'equal':
            items[f'{tag} S{i+1}+{j-i} F{k+1}+{l-k}'] = ['preserved', 'justified-change', 'editorial']
    for n, line in enumerate(b, 1):
        for kind, pattern in CUES.items():
            if re.search(pattern, line, re.I):
                items[f'{kind} F{n}'] = ['necessary', 'quotation', 'disclosure', 'false-positive']
    items['whole argument and rendered copy'] = ['verified']
    return {'source': old, 'final': new, 'items': {
        key: {'allowed': values, 'decision': '', 'basis': ''} for key, values in items.items()}}


def normal(value):
    """Compare stock answers across punctuation, spacing and case."""
    return ''.join(c for c in unicodedata.normalize('NFKC', value).casefold() if c.isalnum())


def specific(value):
    return isinstance(value, str) and normal(value) not in {
        '', 'na', 'none', 'todo', 'tbd', 'ok', 'pending', 'pass', 'yes', 'no',
        'true', 'false', 'reviewed', 'verified', 'unchanged', 'checked', 'done',
        'checkedincontext', 'assessed', 'noissue', 'noissues', 'preserved',
        '原樣', '原样', '已核對', '已核对', '通過', '通过', '無問題', '没问题', '已閱', '已阅',
        'проверено', 'безизменений',
    }


def check(expected, report):
    if not isinstance(report, dict) or set(report) != set(expected):
        raise ValueError('Invalid report')
    for name in ('source', 'final'):
        if expected[name] != report[name]:
            raise ValueError('Changed inventory: ' + name)
    rows = report['items']
    if not isinstance(rows, dict) or rows.keys() != expected['items'].keys():
        raise ValueError('Review coverage mismatch')
    for key, row in expected['items'].items():
        answer = rows[key]
        if (not isinstance(answer, dict) or answer.get('allowed') != row['allowed']
                or answer.get('decision') not in row['allowed']):
            raise ValueError('Unresolved: ' + key)
        basis = answer.get('basis')
        if not specific(basis):
            raise ValueError('Missing basis: ' + key)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['plan', 'check'])
    for arg in ('source', 'final', 'report'):
        p.add_argument(arg)
    args = p.parse_args()
    try:
        expected = plan(args.source, args.final)
        if args.action == 'plan':
            with open(args.report, 'x', encoding='utf-8') as out:
                json.dump(expected, out, ensure_ascii=False, indent=2)
            print('Pending contextual review:', len(expected['items']))
        else:
            check(expected, json.loads(Path(args.report).read_text(encoding='utf-8')))
            print('Inventory and difference coverage verified. Delivery UNASSESSED. '
                  'Use delivery_review.py for the assembled artifact and outstanding findings.')
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
