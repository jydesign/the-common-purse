"""Add tax breaks for 1996 to 2025 to budget.json, beside what was paid out on the same topic.

Run after build_data.py:
    python3 data/build_tax_breaks.py data/BUDGET-2027-PER-4-6.pdf data/BUDGET-2027-DB-1.xlsx data/tax-breaks/history.csv budget.json
Needs pdftotext (from poppler) as well as pandas and openpyxl.

For 2025, tax breaks are Table 10-1 of the 2027 budget's Analytical Perspectives: income tax not collected in fiscal 2025. Refunds that
tax credits pay out (Table 10-4) are left out here, because they are spending and already count as paid out. Earlier years come from
history.csv, which tax-breaks/read_editions.py makes from each year's edition of the same table.
"""
import csv
import json
import re
import subprocess
import sys

import pandas as pd

pdf, authority, past, out = sys.argv[1:5]
YEAR = 2025

# ---- read Table 10-1 ----
text = subprocess.run(['pdftotext', '-layout', '-nopgbrk', pdf, '-'], capture_output=True, text=True, check=True).stdout
start = text.index('Table 10–1. Estimates of Total')
addendum = text.index('Addendum: Aid to State')
ranked = text.index('Table 10–2. Income Tax Expenditures Ranked', addendum)
NUMBER = r'[-–−]?\d[\d,]*'
to_int = lambda s: int(re.sub('[–−]', '-', s).replace(',', ''))
clean = lambda line: re.sub(r'[\x00-\x08\ufffd\u2002\u2003]+', '~', line).strip()  # the dotted leaders come out as odd bytes

rows, number, name = [], None, []
for line in text[start:addendum].split('\n'):
    s = clean(line)
    m = re.match(r'(\d{1,3})\s+(?=[A-Z0-9])(.*)', s)
    if number is None and m and int(m[1]) == len(rows) + 1:
        number, name, s = int(m[1]), [], m[2]
    if number is None or not s:
        continue
    q = re.search(r'((?:\s+' + NUMBER + r'){12})$', ' ' + s)
    if q:
        name.append((' ' + s)[:q.start()])
        official = re.sub(r'[~\s]+', ' ', ' '.join(name)).strip()
        rows.append((official, [to_int(x) for x in q[1].split()]))
        number = None
    else:
        name.append(s)

# ---- check: each row adds up, and Table 10-2 repeats the same 2025 amount and 2026-2035 total ----
assert len(rows) == 175, len(rows)
for official, v in rows:
    assert abs(sum(v[1:11]) - v[11]) <= 60, (official, v)
again = {}
for line in text[ranked:text.index('Table 10–3', ranked)].split('\n'):
    m = re.match(r'(\d{1,3})\s+\D.*?((?:\s+' + NUMBER + r')+)$', clean(line))
    if m and len(m[2].split()) == 3:  # not a page number
        again[int(m[1])] = [to_int(x) for x in m[2].split()]
for n, (official, v) in enumerate(rows, 1):
    assert again[n] == [v[0], v[1], v[11]], (n, official, v, again[n])

# ---- topics: id, name, topics of the Spending lens on the paid side, table rows on the tax break side ----
r = lambda *spans: [n for a, b in spans for n in range(a, b + 1)]
HOMES = r((59, 62), (64, 69))
TOPICS = [
    ('health', 'Health and Medicare', ['medicare', 'health'], r((130, 140))),
    ('social-security', 'Social Security', ['social-security'], r((166, 167))),
    ('defense', 'Defense', ['defense'], [1]),
    ('interest', 'Interest on the debt', ['interest'], [175]),
    ('income', 'Income support and retirement', ['income'], r((141, 165))),
    ('homes', 'Homes and rent', [], HOMES),
    ('business', 'Investing and business', ['business'], [n for n in r((54, 85)) if n not in HOMES]),
    ('veterans', 'Veterans', ['veterans'], r((168, 171))),
    ('education', 'Education, jobs and charity', ['education'], r((101, 129))),
    ('justice', 'Justice and borders', ['justice'], []),
    ('transportation', 'Transportation', ['transportation'], r((86, 91))),
    ('international', 'International', ['international'], r((2, 6))),
    ('disaster', 'Communities and disasters', ['disaster'], r((92, 100))),
    ('environment', 'Land, water and environment', ['environment'], r((39, 46))),
    ('science', 'Science and space', ['science'], r((7, 8))),
    ('government', 'Running government and state aid', ['government'], r((172, 174))),
    ('energy', 'Energy', ['energy'], r((9, 38))),
    ('farms', 'Farms', ['farms'], r((47, 53))),
]
# plain names; anything not here keeps its official wording
PLAIN = {
    1: 'Untaxed military housing and other allowances', 2: 'Income earned abroad', 4: 'Lower rate on foreign subsidiaries', 5: 'Lower rate on certain export income',
    6: 'Export sales companies', 7: 'Writing off research costs early', 8: 'Research credit', 11: 'Oil and gas depletion', 22: 'Clean power production credit',
    23: 'Clean power investment credit', 25: 'Nuclear power credit', 29: 'Clean fuel credit', 30: 'Clean hydrogen credit', 31: 'Electric and clean vehicle credits',
    34: 'New energy-efficient homes', 35: 'Home efficiency improvements', 36: 'Home solar and similar', 37: 'Clean energy factories', 38: 'Clean energy manufacturing',
    44: 'Restoring historic buildings', 45: 'Carbon capture credit', 50: 'Lower rate on some farm income', 54: 'Credit unions', 55: 'Life insurance payouts',
    56: 'Small insurance companies', 58: 'Untaxed value of free bank services', 59: 'Mortgage bonds', 60: 'Rental housing bonds', 61: 'Mortgage interest deduction',
    62: 'Property tax deduction', 63: 'Sales paid in installments', 64: 'Gains on selling a home', 65: 'Rent owners save by living in their own home',
    66: 'Rental loss rules', 67: 'Low-income housing credit', 68: 'Faster write-offs for rentals', 72: 'Lower rate on dividends', 73: 'Lower rate on investment gains',
    74: 'Gains on small company stock', 75: 'Gains never taxed at death', 76: 'Gains on gifts', 78: 'Property swaps', 79: 'Building write-offs',
    80: 'Faster write-offs for equipment', 83: '20% deduction for owner-run businesses', 88: 'Employer-paid parking', 89: 'Employer-paid transit',
    92: 'Airport and dock bonds', 95: 'New markets credit', 99: 'Opportunity Zones', 101: 'Scholarships', 102: 'College tuition credits', 103: 'Student loan interest',
    104: 'College savings plans', 106: 'Private college bonds', 109: 'Gifts to schools and colleges', 110: 'Employer-paid tuition', 113: 'Forgiven student loans',
    115: 'Hiring credit', 120: 'Employee meals and lodging', 121: 'Child care credit', 123: 'Gifts to charity', 124: 'Foster care payments', 125: 'Clergy housing',
    130: 'Employer health insurance', 131: 'Health insurance for the self-employed', 132: 'Health savings accounts', 133: 'Medical expense deduction',
    134: 'Hospital bonds', 135: 'Health insurance premium credit', 137: 'Gifts to health charities', 138: 'Rare disease drug research', 141: 'Child tax credit',
    142: 'Credit for other dependents', 144: "Workers' compensation", 148: 'Traditional pensions', 149: '401(k) and similar plans', 150: 'Individual retirement accounts',
    152: "Saver's credit", 153: 'Retirement plans for the self-employed', 155: 'Employer life insurance', 156: 'Accident and disability insurance',
    158: 'Employee benefit trusts', 161: 'Extra deduction for people 65 and over', 164: 'Earned income tax credit', 165: 'Pandemic relief credits',
    166: 'Untaxed part of Social Security benefits', 167: 'Payroll tax credit on tips', 168: 'Veterans disability compensation', 170: 'GI Bill benefits',
    172: 'State and local bonds', 174: 'State and local tax deduction', 175: 'Savings bonds',
}

# ---- earlier years: match each item to its 2025 wording, so one tax break is one circle all the way through ----
# Table row in 2025 -> how the same item was worded before. Checked in this order.
SAME = [
    (65, 'imputed rental'), (62, 'property tax'), (59, 'mortgage subsidy'), (60, 'rental housing bonds'), (61, 'mortgage interest'), (63, 'installment'),
    (64, 'capital gains exclusion on home'), (66, 'passive loss rules'), (67, 'low-income housing'), (68, 'depreciation on rental'), (54, 'credit union'),
    (55, 'life insurance (savings|death|and annuity)|policyholder income'), (56, 'small property and casualty'), (58, 'interest spread'), (72, 'qualified dividends'),
    (73, r'^capital gains \((other|except)'), (74, 'small corporation stock$'), (75, 'step-up'), (76, 'carryover'), (78, 'like-kind'), (79, 'depreciation of buildings'),
    (80, 'depreciation of machinery'), (83, '20-percent'), (1, 'armed forces personnel'), (2, 'income earned abroad'), (4, 'reduced tax rate on active'),
    (5, 'foreign.derived'), (8, 'increasing research'), (7, 'research and experiment'), (11, 'percentage over cost depletion, (fuels|oil)'),
    (22, '^(renewable |energy )?(electricity )?(energy )?production credit'), (23, 'energy investment credit'), (35, 'energy efficiency improvements to existing'),
    (36, 'residential energy efficient|residential purchases'), (31, 'clean vehicles|clean-fuel burning'), (50, 'capital gains treatment of certain (agri|income)'),
    (92, 'airport'), (88, 'parking'), (89, 'transit'), (101, 'scholarship'), (102, 'post-?secondary'), (103, 'student.loan interest'), (104, 'qualified tuition|state prepaid'),
    (106, 'nonprofit educational'), (113, 'discharge of student'), (109, 'charitable contributions.*education(?!( and|,))'), (137, 'charitable contributions.*(\\(health|to health)'),
    (123, 'charitable contributions'), (110, 'educational assistance'), (115, 'work opportunity'), (121, 'child and dependent care'), (125, 'parsonage'), (120, 'meals and lodging'),
    (130, 'employer contributions for medical'), (131, '^(deductibility of )?self-employed medical'), (132, 'medical savings'), (133, 'deductibility of medical'),
    (134, 'hospital construction|nonprofit health'), (135, 'premium assistance'), (138, 'orphan'), (141, '^child (tax )?credit'), (142, 'other dependent'),
    (144, "work(er|m[ae]n).?s.? compensation benefits"), (148, 'defined benefit|employer plans'), (149, r'401\(k|defined contribution'), (150, 'individual retirement'),
    (153, 'keogh|self-employed plans'), (152, 'income savers'), (155, 'group term life'), (156, 'accident and disability'), (161, 'deduction for the elderly'),
    (164, 'earned income (tax )?credit'), (165, 'recovery rebate'), (166, 'social security benefits|disability insurance benefits|benefits for dependents and surv'),
    (167, 'employer (contributions to social|social security contr)'), (168, 'veterans disability compensation|death benefits and disability'), (170, 'gi bill'),
    (172, 'public purpose'), (174, 'nonbusiness state and local'), (175, 'savings bonds'),
]
# Items that are no longer on the list: plain name, the topic they belong to, earlier wordings.
GONE = [
    ('Foreign profits not yet brought home', 'international', 'deferral of income from controlled foreign'), ('Overseas income of financial firms', 'international', 'deferred taxes for financial firms'),
    ('Export income', 'international', 'extraterritorial income|foreign sales corporations'), ('Export sales source rules', 'international', 'inventory property'),
    ('Allowances for federal workers abroad', 'international', 'federal employees abroad'),
    ('Older rule: gains put into a new home', 'homes', 'deferral of capital gains on home'), ('Older rule: home sale gains, age 55 and over', 'homes', 'home sales for persons age 55'),
    ('Homebuyer credit', 'homes', 'homebuyer'), ('Lower rates for smaller companies', 'business', 'graduated corporation'), ('Small business equipment write-offs', 'business', 'certain small investments'),
    ('Deduction for making things in the U.S.', 'business', 'us production activities'), ('Making Work Pay credit', 'education', 'making work pay'),
    ('American Opportunity college credit', 'education', 'american opportunity'), ('Hope college credit', 'education', 'hope tax credit'), ('Lifetime Learning college credit', 'education', 'lifetime learning'),
    ('Extra exemption for parents of students', 'education', 'parental personal exemption'), ('Unemployment benefits', 'income', 'unemployment (insurance )?benefits$'),
    ("Workers' compensation insurance premiums", 'health', 'compensation insurance premiums'), ('Companies working in U.S. territories', 'government', 'u\\.?s\\.? possessions'),
    ('Alternative fuel production credit', 'energy', 'alternative fuel production credit'), ('Empowerment zones', 'disaster', 'empowerment zones'),
]
TOGETHER = 'Employer retirement plans (pensions and 401(k)s together)'  # one line on the list until fiscal 2000
HEADED = [('national', 'defense'), ('international', 'international'), ('general science', 'science'), ('energy', 'energy'), ('natural', 'environment'), ('agri', 'farms'),
          ('commerce', 'business'), ('transport', 'transportation'), ('community', 'disaster'), ('educ', 'education'), ('health', 'health'), ('income sec', 'income'),
          ('social', 'social-security'), ('veteran', 'veterans'), ('general', 'government'), ('interest', 'interest')]
topic_of = {n: id_ for id_, _, _, numbers in TOPICS for n in numbers}
strip = lambda s: re.sub(r' \d(, ?\d?)?$', '', s).strip(' ,')
key = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().replace('(normal tax method)', ''))
now = {key(strip(official)): n for n, (official, _) in enumerate(rows, 1)}
SAME = [(n, re.compile(p, re.I)) for n, p in SAME]
GONE = [(a, t, re.compile(p, re.I)) for a, t, p in GONE]
first = 1996
series = {}  # (topic, plain name) -> [amounts by year, latest official wording]


def add(topic, plain, official, year, amount):
    got = series.setdefault((topic, plain), [[None] * (YEAR - first + 1), official])
    got[0][year - first] = (got[0][year - first] or 0) + amount
    got[1] = official


other = {}
for x in csv.DictReader(open(past)):
    year, item, amount = int(x['fiscal_year']), x['item'], int(x['millions'])
    gone = next(((a, t) for a, t, p in GONE if p.search(item.replace('U.S.', 'US').replace('U S', 'US')) or p.search(item)), None)
    n = None if gone else now.get(key(item)) or next((n for n, p in SAME if p.search(item)), None)
    if n == 148 and year <= 2000:
        add('income', TOGETHER, item, year, amount)
    elif n:
        add(topic_of[n], PLAIN.get(n, strip(rows[n - 1][0])), item, year, amount)
    elif gone:
        add(gone[1], gone[0], item, year, amount)
    else:
        topic = next(t for h, t in HEADED if x['heading'].startswith(h))
        if topic == 'business' and re.search('mortgage|home|rental|housing', item, re.I):
            topic = 'homes'
        plain = other.setdefault(key(item), [topic, item])  # one topic per item, even where an edition's headings slip
        add(plain[0], plain[1], item, year, amount)
for n, (official, v) in enumerate(rows, 1):
    add(topic_of[n], PLAIN.get(n, strip(official)), strip(official), YEAR, v[0])

# ---- paid out: the Spending lens's own circles, with housing aid moved from income support to homes ----
budget = json.load(open(out))
amount = lambda v, y=YEAR: v[y - budget['first'] - v[0] + 1] if v and 0 <= y - budget['first'] - v[0] < len(v) - 1 else 0
db = pd.read_excel(authority)
named = lambda low, high: set(db.loc[db['Subfunction Code'].between(low, high), 'Account Name'])
RENAMED = {'Tenant-based rent vouchers', 'Project-based rent assistance'}  # build_data.py gives these plainer names
housing = {'income': named(604, 604) | RENAMED, 'business': named(371, 371)}
# each account is named by its place in budget['topics'], so its yearly amounts are not stored twice
paid = {t['id']: [] for t in budget['topics']}
paid['homes'] = []
for ti, t in enumerate(budget['topics']):
    for gi, (group, _, accounts) in enumerate(t['groups']):
        for ai, account in enumerate(accounts):
            if any(amount(account[1], y) for y in range(first, YEAR + 1)):
                paid['homes' if account[0] in housing.get(t['id'], ()) else t['id']].append([ti, gi, ai])

topics, used = [], []
for id_, title, sources, numbers in TOPICS:
    used += numbers
    lost = [[plain, v, official] for (topic, plain), (v, official) in series.items() if topic == id_ and any(v)]
    topics.append({'id': id_, 'name': title, 'paid': [x for s in (sources or ['homes']) for x in paid[s]], 'lost': sorted(lost, key=lambda x: -(x[1][-1] or 0))})
assert sorted(used) == list(range(1, 176)), 'every tax break belongs to one topic'
assert sum(len(t['paid']) for t in topics) == sum(any(amount(a[1], y) for y in range(first, YEAR + 1)) for t in budget['topics'] for g in t['groups'] for a in g[2])
for year in range(first, YEAR + 1):  # nothing lost or doubled on the way
    raw = [v[0] for _, v in rows] if year == YEAR else [int(x['millions']) for x in csv.DictReader(open(past)) if int(x['fiscal_year']) == year]
    assert sum(raw) == sum(x[1][year - first] or 0 for t in topics for x in t['lost']), year
empty = [y for y in range(first, YEAR + 1) if all(x[1][y - first] is None for t in topics for x in t['lost'])]
budget['breaks'] = {'year': YEAR, 'first': first, 'empty': empty, 'topics': topics}
json.dump(budget, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
for t in topics:
    print(f"{t['name']:34}", *(f"{sum(max(0, x[1][y - first] or 0) for x in t['lost']) / 1e3:6.0f}" for y in range(first, YEAR + 1, 3)), len(t['lost']))
print('no list for', empty, ' below zero in 2025:', [x[0] for t in topics for x in t['lost'] if (x[1][-1] or 0) < 0])
