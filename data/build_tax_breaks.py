"""Add 2025 tax breaks to budget.json, beside what was paid out on the same topic.

Run after build_data.py:  python3 data/build_tax_breaks.py data/BUDGET-2027-PER-4-6.pdf data/BUDGET-2027-DB-1.xlsx budget.json
Needs pdftotext (from poppler) as well as pandas and openpyxl.

Tax breaks are Table 10-1 of the 2027 budget's Analytical Perspectives: income tax not collected in fiscal 2025. Refunds that
tax credits pay out (Table 10-4) are left out here, because they are spending and already count as paid out.
"""
import json
import re
import subprocess
import sys

import pandas as pd

pdf, authority, out = sys.argv[1:4]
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

# ---- paid out: the Spending lens's own circles, with housing aid moved from income support to homes ----
budget = json.load(open(out))
i = YEAR - budget['first']
amount = lambda v: v[i - v[0] + 1] if v and 0 <= i - v[0] < len(v) - 1 else 0
db = pd.read_excel(authority)
named = lambda low, high: set(db.loc[db['Subfunction Code'].between(low, high), 'Account Name'])
RENAMED = {'Tenant-based rent vouchers', 'Project-based rent assistance'}  # build_data.py gives these plainer names
housing = {'income': named(604, 604) | RENAMED, 'business': named(371, 371)}
paid = {t['id']: [] for t in budget['topics']}
paid['homes'] = []
for t in budget['topics']:
    for group, _, accounts in t['groups']:
        for account in accounts:
            if amount(account[1]):
                home = account[0] in housing.get(t['id'], ())
                paid['homes' if home else t['id']].append([account[0], group, amount(account[1])])

topics, used = [], []
for id_, title, sources, numbers in TOPICS:
    used += numbers
    p = [x for s in (sources or ['homes']) for x in paid[s]]
    lost = [[PLAIN.get(n, re.sub(r' \d(,\d)?$', '', rows[n - 1][0])), rows[n - 1][1][0], re.sub(r' \d(,\d)?$', '', rows[n - 1][0])] for n in numbers]
    topics.append({'id': id_, 'name': title, 'paid': sorted(p, key=lambda x: -x[2]),
                   'lost': sorted([x for x in lost if x[1] > 0], key=lambda x: -x[1])})
assert sorted(used) == list(range(1, 176)), 'every tax break belongs to one topic'
spending = sum(amount(a[1]) for t in budget['topics'] for g in t['groups'] for a in g[2])
assert sum(x[2] for t in topics for x in t['paid']) == spending
budget['breaks'] = {'year': YEAR, 'topics': topics}
json.dump(budget, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
for t in topics:
    print(f"{t['name']:34}{sum(x[2] for x in t['paid']) / 1e3:9.1f}{sum(x[1] for x in t['lost']) / 1e3:9.1f}")
print('left out, below zero:', [(a, v[0]) for a, v in rows if v[0] < 0])
