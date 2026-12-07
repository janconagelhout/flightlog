#!/usr/bin/env python3
"""Look for the same airframe under two registrations in the log.

1. Same MSN on different registrations in data/flights.csv.
2. Registrations listed in data/airframes.csv or data/NOTES.md (an airframe's earlier/later registrations) that also appear in the log.
"""
import collections, csv, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'flights.csv'), encoding='utf-8')))
norm = lambda r: r.replace('-', '').upper()
logregs = {norm(r['registration']): r['registration'] for r in rows if r['registration']}
by_msn = collections.defaultdict(set)
for r in rows:
    m = r.get('msn', '').strip('()†')
    if m and r['registration']: by_msn[(r['aircraft'].split('-')[0][:2] + ('32' if r['aircraft'][:3] in ('A31','A32','32S') else r['aircraft'].split('-')[0]), m)].add(r['registration'])
dups = {m: regs for m, regs in by_msn.items() if len(regs) > 1}
print('Same MSN under different registrations:', dups or 'none')
hits = []
for line in open(os.path.join(ROOT, 'data', 'NOTES.md'), encoding='utf-8'):
    if not line.startswith('| ') or line.startswith(('| Reg', '|---')): continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    for o in re.findall(r'\b([A-Z0-9]{1,2}-?[A-Z0-9]{2,5})\b', ' '.join(cells[1:])):
        if norm(o) in logregs and norm(o) != norm(cells[0]) and re.search(r'[A-Z]', o) and re.search(r'\d|-', o):
            hits.append((cells[0], logregs[norm(o)]))
af = os.path.join(ROOT, 'data', 'airframes.csv')
if os.path.exists(af):
    for r in csv.DictReader(open(af, encoding='utf-8')):
        for o in r['all_registrations'].split(';'):
            o = o.strip()
            if o and norm(o) in logregs and norm(o) != norm(r['registration']):
                hits.append((r['registration'], logregs[norm(o)]))
print('Other registrations of a found airframe that also appear in the log:', sorted(set(hits)) or 'none')
