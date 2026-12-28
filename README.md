# Federal budget in circles

An interactive map of the United States federal budget from 1976 to the President's 2027 request. Every circle's area is its dollars, so you can see where the money goes, where it comes from, and what is small beside what is large.

![The 2027 federal budget as circles, with Social Security, Defense and Medicare the largest](screenshots/money-out.png)

It is inspired by the idea behind the *Death and Taxes* poster by Jess Bachman, which drew the budget in proportion. This is an independent project with its own design, code and data work. It is not affiliated with the poster or its publisher.

## What you can do

- **Money out:** 18 topics and about 1,000 accounts. Double-click a circle to open it, or show every circle at once.
- **Yearly vote:** show only what Congress votes on each year, and put Defense beside everything else.
- **Money in, by source:** taxes, borrowing and other revenue, at the same dollar scale.
- **Money in, by who pays:** income, federal taxes and what is left, for eight income groups since 1979.
- **What counts as income (experimental):** tax rates on reported income beside rates on all gains, sold or not.
- **What wealth is made of:** homes, stocks, retirement and debt since 1989, by wealth, by race and ethnicity, and for couples, single women and single men.
- **Timeline and compare:** play the years, or compare any two.

![Who paid federal taxes in 2023, by income group](screenshots/who-pays.png)

![What wealth is made of, per $100 owned, by wealth group](screenshots/what-wealth-is-made-of.png)

## Run it

The page loads its data from a file beside it, so it needs a small local server:

    python3 -m http.server 8000

Then open http://localhost:8000. There is no build step. It loads the d3 library and the Figtree font from the internet.

## Rebuild the data

You need Python with pandas and openpyxl.

    python3 data/build_data.py data/BUDGET-2027-DB-1.xlsx data/BUDGET-2027-TAB-11-1.xlsx budget.json data/BUDGET-2027-DB-3.xlsx data/BUDGET-2027-DB-2.xlsx data/BUDGET-2027-TAB-2-1.xlsx data/income-and-wealth

`data/income-and-wealth/scf-groups.json` comes from survey files that are too large to include. To remake it, download the summary extract files from the [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm), put `SCFP1989.csv` to `SCFP2025.csv` in one folder, and run:

    python3 data/build_survey.py that_folder data/income-and-wealth/scf-groups.json

## Sources

| What | Source |
|---|---|
| Spending, receipts, borrowing, inflation | White House budget office, [Public Budget Database, 2027](https://www.govinfo.gov/app/details/BUDGET-2027-DB) and Historical Tables |
| Income and taxes by income group | Congressional Budget Office, [The Distribution of Household Income, 2023](https://www.cbo.gov/publication/62761) |
| Wealth and debt, yearly | Federal Reserve, [Distributional Financial Accounts](https://www.federalreserve.gov/releases/z1/dataviz/dfa) |
| Women and men, debt detail, typical households | Federal Reserve, [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm) |
| Tax on reported income and on all gains | Fox and Liscow, [The Role of Unrealized Gains and Borrowing in the Taxation of the Rich](https://conference.nber.org/conf_papers/f211138/f211138.pdf), Table 1 |

## Before relying on it

- 2027 is the President's request, not law. 2026 is an estimate.
- The six pairs of figures in the experimental view still need a check against the paper's own Table 1.
- The map shows proportions and changes. It does not show causes, and it does not argue for a policy.

[CONTEXT.md](CONTEXT.md) covers the goal, the design decisions, how the numbers work, and ideas that are still open.

Built with [Claude Code](https://claude.com/claude-code). Icons are from [Lucide](https://lucide.dev); see [THIRD_PARTY.md](THIRD_PARTY.md).
