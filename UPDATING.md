# Keeping the data current

Two checks a year cover it: a main one in **mid-April** and a smaller one in **mid-October**. No source needs watching in between.

Last checked: December 28, 2026.

## What to check, and when

| Source | Feeds | Now in the map | New data | Check |
|---|---|---|---|---|
| [Federal budget database](https://www.govinfo.gov/app/collection/budget) and Historical Tables | Spending, Yearly vote, Source, the federal side of Whole and States, and inflation for everything | 1976 to 2025, estimates for 2026, and the 2027 request | Yearly. The 2027 files are dated April 3, 2026, and those for 2023 to 2025 are dated March | April |
| [Treasury tax breaks](https://home.treasury.gov/policy-issues/tax-policy/tax-expenditures) | Tax breaks | 1996 to 2025 | Yearly. The FY2028 tables, which start with 2026, are already out. They wait for final 2026 spending, so both halves show a finished year | April |
| [Census, state finances](https://www.census.gov/programs-surveys/state.html) | States, Whole | 2012 to 2024 | Yearly. Released in March in 2025 and 2026 | April |
| [Census, state and local finances](https://www.census.gov/programs-surveys/gov-finances.html) | Cities and towns in Whole and States | 2024 | Yearly, with no date confirmed. Older years are also revised | October |
| [CBO household income](https://www.cbo.gov/topics/income-distribution) | People | 1979 to 2023 | No fixed date. The last two came in January and September 2026 | Both |
| [Federal Reserve, yearly wealth](https://www.federalreserve.gov/releases/z1/dataviz/dfa) | Wealth, and the wealth notes in People | 1989 to the third quarter of 2026 | [Every quarter](https://www.federalreserve.gov/releases/z1/release-dates.htm). It moves slowly, so twice a year is plenty | Both |
| [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm) | Women and men, debt detail and typical households in Wealth | 1989 to 2025 | Every three years. Next is the 2028 survey, probably out in 2029 | October 2029 |
| Fox and Liscow study | Definition | Draft of October 2024 | One study, with no schedule. Look for a final version | April |

If a check finds nothing new, only the two "checked" dates change: "Last checked" here and "Data checked" on the home page.

## The April update

The new budget moves the whole map forward a year, so do these together.

1. Download the new edition of each `BUDGET-2027-*` file in `data/`. File names and table numbers can change between editions.
2. Change the years written into the scripts: `2027` as the dollar year in `build_data.py` and `build_place.py`, and `YEAR` in `build_tax_breaks.py`.
3. For tax breaks, add the year that is now one back to `data/tax-breaks/history.csv`, and check the row numbers in `TOPICS`, `PLAIN` and `SAME`. The Treasury renumbers its list when items come and go.
4. Rebuild with the commands in the [README](README.md#rebuild-the-data), in that order.
5. In `index.html`, change `DONE` (the last finished year) and `ASKED` (the request year). Then search for the old years, because many notes name one, such as "In 2027 dollars".
6. Update the "Data checked" line at the bottom of the home page (class `asof` in `index.html`), "Last checked" and the "Now in the map" column above, and the README's sources and screenshots.

Every past amount will change a little, because the dollar year moves. That is expected.

## Before it goes live

- The scripts stop if totals do not match their source. Do not loosen a check without finding out why it failed.
- Look for sudden jumps in the newest year. A renamed account or a new heading can look like a real change. If a year has no usable data, show the message for that instead of the number.
- Reread the notes that explain a jump or name a law. Some will no longer fit.
- Run the [browser checks](tests/README.md), then open every lens on a computer and a phone.
- Upload both `index.html` and `budget.json` to the website.
