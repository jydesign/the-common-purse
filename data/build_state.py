"""Build every state's finances from the Census Bureau's Annual Survey of State Government Finances.

    python3 data/build_state.py data/states

Needs pandas. The folder holds GS00STATEFIN01.zip and the two state population files, and gets one JSON file per state.
Amounts are millions of dollars as spent, in the state's own fiscal years (July to June for most).
Spending is general plus utility spending. Pension and unemployment benefits are kept apart as
`trust`, because the Census Bureau stopped counting them in total spending from 2022. State-run liquor stores
are kept apart as `liquor`: they mostly buy stock and sell it again, and the Census Bureau does not count them
in general spending either.
"""
import csv, json, os, sys, zipfile
import pandas as pd

folder = sys.argv[1]

# topic: (name, function codes). Ids match the federal topics where the purpose matches.
TOPICS = {
    'health': ('Medicaid, health and welfare',
               '32 36 42 43 67 68 73 74 75 77 79'),
    'education': ('Education', '12 16 18 19 21 52'),
    'transportation': ('Transportation', '01 44 45 46 60 87 94'),
    'justice': ('Courts, police and prisons', '04 05 24 25 62 66'),
    'housing': ('Housing and community development', '50'),
    'environment': ('Land, water and environment', '54 55 56 59 61 80 81 91'),
    'government': ('Running the government', '22 23 26 29 31'),
    'local-aid': ('General aid to cities and towns', '30'),
    'interest': ('Interest on the debt', '89I'),
    'other': ('Everything else', '03 85 89 92 93'),
}
WHERE = {c: t for t, (_, codes) in TOPICS.items() for c in codes.split()}
KIND = {'E': 'run', 'F': 'build', 'G': 'build', 'I': 'interest', 'J': 'aid-people',
        'K': 'build', 'L': 'to-state', 'M': 'to-local', 'N': 'to-local', 'O': 'to-local', 'P': 'to-local',
        'Q': 'to-local', 'R': 'to-local', 'S': 'to-federal'}

with zipfile.ZipFile(os.path.join(folder, 'GS00STATEFIN01.zip')) as z, z.open('GS00STATEFIN01.dat') as h:
    everything = pd.read_csv(h, sep='|', dtype=str)
everything = everything.rename(columns={'#YEAR': 'YEAR'})
everything['AMOUNT'] = pd.to_numeric(everything.AMOUNT) / 1000


def row(s):
    return [round(float(v), 1) for v in s]


def topic(code):
    if code == 'I89':
        return 'interest'
    if code in ('B30', 'B89'):  # grants the survey does not tie to one purpose
        return None
    return WHERE[code[1:]]


people = {}  # by state, then year
for f in ('nst-est2020-alldata.csv', 'NST-EST2025-ALLDATA.csv'):
    with open(os.path.join(folder, f), encoding='latin-1') as h:
        for r in csv.DictReader(h):
            if r['SUMLEV'] in ('40', '040'):
                people.setdefault(r['STATE'].zfill(2), {}).update(
                    {k[-4:]: int(v) for k, v in r.items() if k.startswith('POPESTIMATE') and k[-4:].isdigit()})


def build(fips):
    d = everything[everything.ST == fips]
    state = d.GEO_LABEL.iloc[0]
    items = d[(d.ITEM_CODE != 'AGG') & ~d.ITEM_CODE_LABEL.str.startswith('Exhibit')].drop_duplicates(['YEAR', 'ITEM_CODE'])
    total = d[d.ITEM_CODE == 'AGG'].drop_duplicates(['YEAR', 'AGG_DESC']).pivot(index='AGG_DESC', columns='YEAR', values='AMOUNT').fillna(0)
    P = items.pivot(index='ITEM_CODE', columns='YEAR', values='AMOUNT').fillna(0)
    label = items.sort_values('YEAR').drop_duplicates('ITEM_CODE', keep='last').set_index('ITEM_CODE').ITEM_CODE_LABEL
    years = list(P.columns)
    spend = [c for c in P.index if c[0] in KIND and c[1:] != '90' and P.loc[c].any()]
    liquor = [c for c in P.index if c[0] in KIND and c[1:] == '90']
    fed = [c for c in P.index if c[0] == 'B' and P.loc[c].any()]

    # Every year must add up to the Census Bureau's own totals.
    # Direct general, utility, and aid to other governments (which includes aid to local transit).
    gap = P.loc[spend].sum() - total.loc[['SF0176', 'SF0402', 'SF0134']].sum()
    assert gap.abs().max() < .01, gap.to_dict()
    gap = P.loc[fed].sum() - total.loc['SF0004']
    assert gap.abs().max() < .01, gap.to_dict()

    topics = []
    for id_, (name, _) in TOPICS.items():
        codes = [c for c in spend if topic(c) == id_]
        if codes:
            grants = [c for c in fed if topic(c) == id_]
            topics.append({'id': id_, 'name': name, 'total': row(P.loc[codes].sum()),
                           'federal': row(P.loc[grants].sum()) if grants else [0] * len(years),
                           'items': [[c, label[c].split(' - ', 1)[-1], KIND[c[0]], row(P.loc[c])] for c in codes]})

    own = {'personal-income-tax': ['T40'], 'company-income-tax': ['T41'], 'sales-tax': ['T09'],
           'other-taxes': [c for c in P.index if c[0] == 'T' and c not in ('T40', 'T41', 'T09')],
           'fees-and-charges': [c for c in P.index if c[0] == 'A' and c != 'A90'],
           'other': [c for c in P.index if c[0] == 'U']}
    sources = {'federal-grants': row(P.loc[fed].sum()), **{k: row(P.loc[v].sum()) for k, v in own.items()},
               'local-governments': row(P.loc[[c for c in P.index if c[0] == 'D']].sum())}
    gap = P.loc[fed + sum(own.values(), []) + [c for c in P.index if c[0] == 'D']].sum() - total.loc['SF0002'] - total.loc['SF0102']
    assert gap.abs().max() < .01, gap.to_dict()

    json.dump({'state': state, 'fips': fips, 'years': [int(y) for y in years], 'people': [people[fips][y] for y in years],
               'topics': topics,
               'federal_other': row(P.loc[[c for c in fed if topic(c) is None]].sum()), 'sources': sources,
               'liquor': row(P.loc[liquor].sum()),
               'trust': {'unemployment': row(total.loc['SF0438']), 'pensions': row(total.loc['SF0441']),
                         'other': row(total.loc['SF0437'] - total.loc['SF0438'] - total.loc['SF0441'])}},
              open(os.path.join(folder, state.lower().replace(' ', '-') + '.json'), 'w'), separators=(',', ':'))
    print(state, years[0], years[-1], 'adds up in every year')


for fips in sorted(everything.ST.unique()):
    if fips != '00':  # the national total
        build(fips)
