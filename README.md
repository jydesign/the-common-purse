<img src="logo.svg" width="88" alt="">

# The Common Purse

**Public money through different lenses.** See it live at [jydesign.com/the-common-purse](https://jydesign.com/the-common-purse/).

An interactive look at public money in the United States: the federal budget from 1976 to the President's 2027 request, and spending in all 50 states from 2012 to 2024. Every circle's area is its dollars, so you can see what is small beside what is large. Each lens looks at that money from a different angle and asks one question.

| Lens | Question |
|---|---|
| **Spending** | Where does it go? |
| **Yearly vote** | What does Congress decide each year? |
| **Source** | Where does it come from? |
| **People** | Who pays, and what's left? |
| **Wealth** | What do people own and owe? |
| **Definition** (experimental) | What counts as income? |
| **Whole** | How big is the whole purse? |
| **States** | How does my state compare? |

Every lens also says what it leaves out.

The home page has a tile for each question, plus one for tax breaks, and the logo always leads back to it.

![The home page: one tile for each question, each with a small picture drawn to scale](screenshots/home.png)

![The Spending lens: the 2025 federal budget as circles, with Social Security, Medicare and Defense the largest](screenshots/spending.png)

It is inspired by the idea behind the *Death and Taxes* poster by Jess Bachman, which drew the budget in proportion. This is an independent project with its own design, code and data work. It is not affiliated with the poster or its publisher.

## What you can do

- **Spending:** 18 topics and about 1,000 accounts. Double-click a circle to open it, or show every circle at once. It opens on 2025, the last finished year, and a button by the timeline shows the President's 2027 request.
- **Spending, with tax breaks:** for 1996 to 2025, with a timeline, each topic as two halves at one scale, money paid out beside tax that was never collected. Open a topic to see the actual tax breaks. Links such as `#tax-breaks-homes` open one directly.
- **Yearly vote:** only what Congress votes on each year, by topic or with Defense beside everything else.
- **Source:** taxes, borrowing and other revenue, at the same dollar scale as spending.
- **People:** income, federal taxes and what is left, for eight income groups since 1979.
- **Definition:** tax rates on reported income beside rates on all gains, sold or not.
- **Wealth:** homes, stocks, retirement and debt since 1989, by wealth, by race and ethnicity, and for couples, single women and single men.
- **Whole:** all federal, state and local spending for 2024 together, by government or by topic, with each dollar counted once.
- **States:** any of the 50 states beside the federal government, beside another state, or on its own, per person, from 2012 to 2024. The part paid by federal grants is marked. Beside the federal government it adds an approximate combined total that counts those grants once. Beside another state it shows the difference. Links such as `#ohio` and `#ohio-and-texas` open a comparison directly.

Scale, time and compare work as tools across the lenses: zoom in, play the years, or compare any two where the data allows. Once you change a view, a Reset button beside its question puts it back. On phones, a switch at the bottom moves between the circles and the details.

![Spending with tax breaks: each topic as two halves, paid out on the left and tax breaks on the right](screenshots/tax-breaks.png)

![The People lens: who paid federal taxes in 2023, by income group](screenshots/people.png)

![The Wealth lens: what each group owns per $100, by wealth group](screenshots/wealth.png)

![The States lens: Massachusetts and federal spending per person in 2024, side by side](screenshots/place.png)

![The Whole lens: federal, state and local spending in 2024 as three circles](screenshots/whole.png)

## Run it

The page loads its data from a file beside it, so it needs a small local server:

    python3 -m http.server 8000

Then open http://localhost:8000. There is no build step. It loads the d3 library and the Figtree font from the internet.

## Host it

Put `index.html` and `budget.json` together in a folder on any web server. Both are needed, and nothing has to be installed. The live site is a copy, so upload both files again after a change. Include `LICENSE` and `THIRD_PARTY.md` to keep the license and the notices for the icons.

## Rebuild the data

You need Python with pandas and openpyxl, and `pdftotext` (part of poppler) for the tax breaks.

    python3 data/build_data.py data/BUDGET-2027-DB-1.xlsx data/BUDGET-2027-TAB-11-1.xlsx budget.json data/BUDGET-2027-DB-3.xlsx data/BUDGET-2027-DB-2.xlsx data/BUDGET-2027-TAB-2-1.xlsx data/income-and-wealth

`data/income-and-wealth/scf-groups.json` comes from survey files that are too large to include. To remake it, download the summary extract files from the [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm), put `SCFP1989.csv` to `SCFP2025.csv` in one folder, and run:

    python3 data/build_survey.py that_folder data/income-and-wealth/scf-groups.json

The Whole and States lenses and the tax breaks are added last, because `build_data.py` starts `budget.json` over:

    python3 data/build_state.py data/states
    python3 data/build_place.py data/BUDGET-2027-DB-2.xlsx data/states budget.json
    python3 data/build_tax_breaks.py data/BUDGET-2027-PER-4-6.pdf data/BUDGET-2027-DB-1.xlsx data/tax-breaks/history.csv budget.json

[data/tax-breaks/README.md](data/tax-breaks/README.md) covers the earlier years of tax breaks.

[data/states/README.md](data/states/README.md) covers the state data and its gaps.

## Keep it current

The data was last checked in December 2026. It needs a main update each spring, after the new federal budget comes out, and a smaller check each fall. [UPDATING.md](UPDATING.md) lists every source, what the map has now, when to expect more, and the steps.

## Work on it

[AGENTS.md](AGENTS.md) is the place to start, for people and AI assistants alike: what to read, the rules to keep, and how the page is put together. [`tests/`](tests/README.md) has checks that use every lens in a real browser.

## Sources

| What | Source |
|---|---|
| Spending, receipts, borrowing, inflation | White House budget office, [Public Budget Database, 2027](https://www.govinfo.gov/app/details/BUDGET-2027-DB) and Historical Tables |
| Income and taxes by income group | Congressional Budget Office, [The Distribution of Household Income, 2023](https://www.cbo.gov/publication/62761) |
| Who benefits from tax breaks, 2019 | Congressional Budget Office, [The Distribution of Major Tax Expenditures in 2019](https://www.cbo.gov/publication/57413) |
| Wealth and debt, yearly | Federal Reserve, [Distributional Financial Accounts](https://www.federalreserve.gov/releases/z1/dataviz/dfa) |
| Women and men, debt detail, typical households | Federal Reserve, [Survey of Consumer Finances](https://www.federalreserve.gov/econres/scfindex.htm) |
| State spending, grants and revenue | Census Bureau, [Annual Survey of State Government Finances](https://www.census.gov/programs-surveys/state.html), and its population estimates |
| Local spending, 2024 | Census Bureau, [Annual Survey of State and Local Government Finances](https://www.census.gov/programs-surveys/gov-finances.html) |
| Tax breaks by purpose, 1996 to 2025 | Treasury estimates printed in the 1998 to 2025 budgets, the [Treasury's own tables](https://home.treasury.gov/policy-issues/tax-policy/tax-expenditures) for 2024, and for 2025 the 2027 budget's [Analytical Perspectives, Table 10-1](https://www.govinfo.gov/content/pkg/BUDGET-2027-PER/pdf/BUDGET-2027-PER-4-6.pdf) |
| Overall size of tax breaks | Joint Committee on Taxation, as [reported by the Committee for a Responsible Federal Budget](https://www.crfb.org/blogs/jct-projects-tax-expenditures-will-be-23t-2026) |
| Tax on reported income and on all gains | Fox and Liscow, [How Much Do Unrealized Gains and Borrowing Reduce the Income Taxes of the Rich?](https://conference.nber.org/conf_papers/f211138/f211138.pdf), draft of October 14, 2024, Table 1. A January 2025 draft is titled "The Role of Unrealized Gains and Borrowing in the Taxation of the Rich". |

## Before relying on it

- 2027 is the President's request, not law. 2026 is an estimate.
- The Definition lens uses an October 2024 draft of one study. Its figures match that draft's Table 1, but a later draft may differ.
- The same program can have two numbers. Spending shows what agencies were allowed to commit, before premiums and fees come off. Whole and States show what was spent, after they come off.
- Tax breaks are estimates, and what counts as one is partly a judgment. They affect each other, so their totals are rough sizes.
- The map shows proportions and changes. It does not show causes, and it does not argue for a policy.

[CONTEXT.md](CONTEXT.md) covers the goal, the design decisions, how the numbers work, and ideas that are still open.

## License

The code, the written text and the logo are under the [MIT License](LICENSE). It does not cover the source data, which comes from the publishers listed under Sources, or the third-party parts listed in [THIRD_PARTY.md](THIRD_PARTY.md).

Built with [Claude Code](https://claude.com/claude-code). Icons are from [Lucide](https://lucide.dev); see [THIRD_PARTY.md](THIRD_PARTY.md).
