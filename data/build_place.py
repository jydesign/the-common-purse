"""Add the Place lens to budget.json: state and federal spending per person, by matching topics.

    python3 data/build_place.py data/BUDGET-2027-DB-2.xlsx data/states budget.json

Run it after build_data.py and build_state.py. Federal amounts are net outlays, so both sides show money
actually spent. Dollars per person are in 2027 dollars.
"""
import csv, glob, json, os, sys, zipfile
import pandas as pd

outlays, folder, out = sys.argv[1:4]
budget = json.load(open(out))

# id, federal name, budget subfunctions (first, last). Housing aid moves out of income support here, to sit
# beside the states' housing spending. Topics with no state match keep their own circle or join "other".
FEDERAL = [
    ('health', 'Medicare', [(570, 579)]),
    ('health', 'Medicaid and health', [(550, 559)]),
    ('education', 'Education and jobs', [(500, 509)]),
    ('transportation', 'Transportation', [(400, 409)]),
    ('justice', 'Justice and borders', [(750, 759)]),
    ('housing', 'Housing and communities', [(604, 604), (451, 452)]),
    ('environment', 'Land, water and environment', [(300, 309)]),
    ('government', 'Running the government', [(800, 809)]),
    ('interest', 'Interest on the debt', [(900, 909)]),
    ('social-security', 'Social Security', [(650, 659)]),
    ('defense', 'Defense', [(50, 59)]),
    ('income', 'Income support', [(600, 603), (605, 609)]),
    ('veterans', 'Veterans', [(700, 709)]),
    ('international', 'International', [(150, 159)]),
    ('other', 'Everything else', [(250, 259), (270, 279), (350, 359), (370, 379), (453, 453)]),
]
# Massachusetts 2014: the Census file records most school aid under financial administration.
SKIP = {'Massachusetts': [2014]}
states = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(folder, '*.json')))]
years = states[0]['years']
assert all(s['years'] == years for s in states)

d = pd.read_excel(outlays)
code = d['Subfunction Code'].astype(int)
money = pd.DataFrame({y: pd.to_numeric(d[str(y)], errors='coerce').fillna(0) / 1e3 for y in years})  # $ millions
people = {}
for f in ('nst-est2020-alldata.csv', 'NST-EST2025-ALLDATA.csv'):
    with open(os.path.join(folder, f), encoding='latin-1') as h:
        for r in csv.DictReader(h):
            if r['SUMLEV'].zfill(3) == '010':
                people.update({int(k[-4:]): int(v) for k, v in r.items() if k.startswith('POPESTIMATE') and k[-4:].isdigit()})
price = {y: budget['deflator'][y - budget['first']] for y in years}


def each(values, pop):
    return [round(v * 1e6 / p / price[y]) for v, p, y in zip(values, pop, years)]


def local(s):
    """What cities, towns and counties spent in 2024 from their own money, as a low and a high estimate.

    State aid is taken out because it is already in the state's spending, and direct federal grants because they are
    already in federal spending. The state and the local governments report different amounts of aid, hence two figures.
    """
    spent = aid = grants = 0
    with zipfile.ZipFile(os.path.join(folder, '24statetypepu.zip')) as z:
        for line in z.read('24statetypepu.txt').decode().splitlines():
            if line[:3] == s['fips'] + '3':
                kind, v = line[4], float(line[8:20]) / 1e3
                spent += v if kind in 'EFGIJ' else 0
                aid += v if kind == 'C' else 0
                grants += v if kind == 'B' else 0
    sent = sum(i[3][-1] for t in s['topics'] for i in t['items'] if i[2] == 'to-local')
    return sorted(round((spent - grants - a) * 1e6 / s['people'][-1] / price[2024]) for a in (aid, sent))


us = [people[y] for y in years]
used, federal = pd.Series(False, index=d.index), []
for id_, name, codes in FEDERAL:
    pick = pd.concat([code.between(a, b) for a, b in codes], axis=1).any(axis=1)
    assert not (pick & used).any()
    used |= pick
    federal.append({'id': id_, 'name': name, 'v': each(money[pick].sum(), us)})
left = money[~used].sum()   # receipts the budget does not assign to a purpose
gap = money.sum() - pd.Series({y: budget['money_in']['outlays'][y - budget['first']] for y in years})
assert gap.abs().max() < 2, gap.to_dict()

budget['place'] = {'years': years, 'federal': federal, 'unassigned': each(left, us), 'states': [{
    'name': s['state'],
    'skip': SKIP.get(s['state'], []),
    'topics': [{'id': t['id'], 'name': t['name'], 'v': each(t['total'], s['people']), 'fed': each(t['federal'], s['people']),
                'kinds': {k: each([sum(x) for x in zip(*[i[3] for i in t['items'] if i[2] == k])], s['people'])
                          for k in dict.fromkeys(i[2] for i in t['items'])}} for t in s['topics']],
    'grants': each(s['sources']['federal-grants'], s['people']), 'loose': each(s['federal_other'], s['people']),
    'local': local(s),
    'trust': each([sum(x) for x in zip(*s['trust'].values())], s['people']),
    'sources': [[k, v[-1]] for k, v in s['sources'].items()]} for s in states]}
json.dump(budget, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
for y in (0, 9, -1):
    print(years[y], 'federal per person', sum(f['v'][y] for f in federal), 'unassigned', budget['place']['unassigned'][y],
          *[(s['name'], sum(t['v'][y] for t in s['topics']), 'grants', s['grants'][y]) for s in budget['place']['states']])
