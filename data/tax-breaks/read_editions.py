"""Read the Treasury's yearly list of tax breaks out of each year's budget, 1998 to 2026 editions.

    python3 data/tax-breaks/read_editions.py <folder with the downloads> data/tax-breaks/history.csv

The first column of each edition's "Estimates of Total Income Tax Expenditures" table covers the fiscal
year two years before the edition, so the 1998 edition gives 1996. The downloads are listed in README.md
beside this script. They are named e<edition>.htm (1998 to 2009), e<edition>.xls (2012) and
e<edition>.pdf (the rest). The 2026 list is the Treasury's own workbook, e2026.xlsx, because that budget
did not include the table on govinfo. Needs pdftotext, xlrd and openpyxl.
"""
import csv, os, re, subprocess, sys

folder, out = sys.argv[1:3]
EDITIONS = [*range(1998, 2027)]  # 2027 is read by build_tax_breaks.py
HEADINGS = ['national defense', 'international affairs', 'general science', 'energy', 'natural resources', 'agriculture',
            'commerce and housing', 'transportation', 'community and regional', 'education, training', 'health', 'income security',
            'social security', 'veterans', 'general purpose', 'general government', 'interest', 'addendum']


def text(edition):
    if edition <= 2009:
        return open(os.path.join(folder, f'e{edition}.htm'), errors='replace').read()
    pdf = os.path.join(folder, f'e{edition}.pdf')
    return subprocess.run(['pdftotext', '-layout', '-nopgbrk', pdf, '-'], capture_output=True, text=True, errors='replace').stdout


def from_text(edition):
    lines = text(edition).split('\n')
    title = re.compile(r'table \d+[-–]1\.\s.*(estimates of total|total revenue loss)', re.I)
    start = next(i for i, l in enumerate(lines) if title.search(l) and not re.search(r'[.\ufffd]{5}|\.\.\.\d', l) and 'ontinued' not in l
                 and any('million' in x.lower() for x in lines[i:i + 6]))
    end = next((i for i in range(start + 20, len(lines)) if re.search(r'table \d+[-–]2[A-Za-z]?\.', lines[i], re.I)), len(lines))
    n = 8 if edition <= 2015 else 12  # years shown, plus the multi-year total
    rows, heading, name, last = [], None, '', None
    for line in lines[start:end]:
        line = re.sub(r'<[^>]+>', '', line).replace('&amp;', '&')
        if edition <= 2009:
            line = re.sub(r'^(\s*)\.{5,}(\s+[A-Z])', r'\1         \2', line)
            cells = line.split()
            if len(cells) > 8 and all(re.fullmatch(r'-?[\d,]+|\.{5,}|-{2,}', x) for x in cells[-8:]):
                line = ' '.join(cells[:-8]) + '  ' + ' '.join(x if re.search(r'\d', x) else '0' for x in cells[-8:])
        t = re.sub(r'[\ufffd\u2024\u2026]+|\.{2,}', ' ~ ', line).strip()
        if not t or re.search(r'table \d|million|^-{10}|perspectives|tax expenditures\b.{0,3}\s*\d+\b|^\d+\s+\d+\.\s+tax exp|^20\d\d[-–]|corporations and|provision', t, re.I):
            continue
        low = re.sub(r'[^a-z, ]', '', t.lower()).strip()
        if (not re.search(r'\d', t) and '~' not in t and any(low.startswith(h) for h in HEADINGS) and (t.endswith(':') or t[0].isupper())
                and len(t) < 75 and (not name.strip() or t.endswith(':') or edition <= 2009)):
            heading, last = low, None
            continue
        if low.startswith('addendum'):
            heading = 'addendum'
            continue
        if len(re.findall(r'\b(?:19|20)\d\d\b', t)) >= 5:
            name = ''
            continue
        words, numbers = t.split(), []
        while words and len(numbers) < n:
            x = words[-1].replace('–', '-').replace('−', '-').replace('$', '')
            if re.fullmatch(r'-?\d{1,3}(,\d{3})*|-?\d{4,7}', x):
                numbers.insert(0, int(x.replace(',', '')))
            elif x in ('*', '**', '--', '---'):
                numbers.insert(0, 0)
            else:
                break
            words.pop()
        label = re.sub(r'\s+', ' ', ' '.join(words).replace('~', ' ')).strip()
        if len(numbers) == n and not (numbers[-1] in range(1994, 2036) and not any(numbers[:-1])):
            rows.append([heading, (name + ' ' + label).strip(), numbers])
            name, last = '', rows[-1]
        elif 2001 <= edition <= 2009 and last and not re.match(r'\d+\s', label):
            last[1] += ' ' + label
        else:
            name = ' '.join(filter(None, [name, label] + [str(v) for v in numbers])).strip()
    return rows


def from_sheet(edition):
    import xlrd
    sheet, rows, heading = xlrd.open_workbook(os.path.join(folder, f'e{edition}.xls')).sheets()[0], [], None
    for i in range(6, sheet.nrows):
        v = sheet.row_values(i)
        label = ' '.join(str(x) for x in v[:3] if x != '' and not isinstance(x, float)).strip()
        if any(isinstance(x, float) for x in v[3:11]):
            rows.append([heading, label, [int(x) if isinstance(x, float) else 0 for x in v[3:11]]])
        elif any(label.lower().startswith(h) for h in HEADINGS):
            heading = label.lower().split(':')[0]
    return rows


def from_workbook(edition):
    import openpyxl
    book = openpyxl.load_workbook(os.path.join(folder, f'e{edition}.xlsx'), data_only=True)

    def table(sheet):
        rows, heading = [], None
        for cells in sheet.iter_rows(values_only=True):
            cells = [c for c in cells if c is not None]
            label = ' '.join(str(c) for c in cells if isinstance(c, str)).strip()
            numbers = [c for c in cells if isinstance(c, (int, float))]
            if len(numbers) >= 12 and label:
                rows.append([heading, f'{int(numbers[0])} {label}' if len(numbers) == 13 else label, [int(c) for c in numbers[-12:]]])
            elif any(label.lower().startswith(h) for h in HEADINGS) and len(label) < 75:
                heading = label.lower().split(':')[0]
        return rows
    total, companies, people = (table(book[n]) for n in book.sheetnames[:3])
    # the tables for companies and for people number the items the same way, and add up to the total
    item = lambda rows: {r[1].split()[0]: r[2][0] for r in rows if r[1][0].isdigit()}
    a, b, c = item(total), item(companies), item(people)
    differ = {k: (v, b.get(k), c.get(k)) for k, v in a.items() if abs(v - b.get(k, 0) - c.get(k, 0)) > 10}
    print(edition, len(a), 'items against the split tables, differing:', differ)
    assert len(a) > 150 and len(differ) <= 3
    return total


def tidy(name):
    name = re.sub(r'\[\[Page \d+\]\]|\x08|\\\d+\\|\ufeff', ' ', name)
    name = re.sub(r'^.*?:\s+(?=\d+ )', '', name)
    name = re.sub(r'^\D{0,60}?\b(\d{1,3}) (?=[A-Z0-9])', '', name)
    name = re.sub(r'\s(Housing|Commerce|Other|Income security|Energy|International Affairs)\s*:?\s*$', '', name.strip())
    name = re.sub(r'- (?=[a-z])', '-', re.sub(r'\s+', ' ', name))
    return re.sub(r'[ .]*\d{0,2}(/|, ?\d?)?$', '', name).strip(' .:,')


# The 2005 edition's narrow columns break these three rows across lines, so they are typed in from the page.
FIXES = {2005: {'Deferral of income from post sales': ('Deferral of income from post 1987 installment sales', 1080),
                'accelerated depreciation of buildings': ('Accelerated depreciation of buildings other than rental housing (normal tax method)', -2290),
                'accelerated 48,520': ('Expensing of certain small investments (normal tax method)', 1030)}}
found = []
for edition in EDITIONS:
    rows = from_sheet(edition) if edition == 2012 else from_workbook(edition) if edition == 2026 else from_text(edition)
    span = 5 if len(rows[0][2]) == 8 else 10
    off = [r for r in rows if abs(sum(r[2][-1 - span:-1]) - r[2][-1]) > max(60, abs(r[2][-1]) * .004)]
    assert len(rows) > 120 and len(off) <= 5, (edition, len(rows), off)  # the few that differ are slips in the printed tables
    for heading, name, numbers in rows:
        if (heading or '').startswith('addendum'):
            continue
        clean, amount = tidy(name), numbers[0]
        for start, fix in FIXES.get(edition, {}).items():
            if clean.lower().startswith(start.lower()):
                clean, amount = fix
        if edition == 2005 and 'Capital gains exclusion on home sales' in clean:
            clean = 'Capital gains exclusion on home sales'
        found.append([edition - 2, edition, heading or 'national defense', clean, amount])
    if edition == 2005:
        found.append([2003, 2005, 'commerce and housing', 'Accelerated depreciation of machinery and equipment (normal tax method)', 48520])
    print(edition, len(rows), 'rows,', len(off), 'whose printed total differs')
with open(out, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['fiscal_year', 'edition', 'heading', 'item', 'millions'])
    w.writerows(found)
