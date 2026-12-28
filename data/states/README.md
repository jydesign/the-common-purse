# State data

The data behind the Place lens. `data/build_place.py` turns it into dollars per person and adds it to `budget.json`.

`massachusetts.json` holds Massachusetts state government finances for 2012 to 2024, from the Census Bureau's [Annual Survey of State Government Finances](https://www.census.gov/programs-surveys/state.html). To rebuild it:

    python3 data/build_state.py data/states 25 data/states/massachusetts.json

The number is the state's two-digit FIPS code, so the same command works for other states. New York, California and Texas have been tried and also add up in every year.

## What was checked

- Spending, federal grants and revenue each add up to the Census Bureau's own totals in all 13 years. The script stops if they do not.
- The 2024 amounts match a second Census file, the State and Local Government Finances public use file. That file combines the natural resources items, which match as a group.

## Gaps to know about

- **It is the state government only.** Cities, towns and counties are not included, except as money the state sends them. `build_place.py` estimates what they spent from their own money in 2024 from `24statetypepu.zip`, as a range, because the state ($14.9 billion) and the local governments ($12.2 billion) report different amounts of state aid. The local side is a survey estimate.
- **It stops at fiscal 2024.** The federal side runs to the 2027 request.
- **It shows purposes, not programs.** From 2022, health coverage and cash help are reported as one "welfare" amount, so MassHealth cannot be separated from the rest.
- **Federal grants are matched to purposes approximately.** Some grants ($2.1 billion in 2024) are not tied to any purpose and are kept in `federal_other`.
- **Federal grants are already in the federal circles.** Adding state and federal totals together would count them twice, so the lens takes grants out of the state side before it adds the two.
- **Pensions and unemployment benefits are kept apart** in `trust`, because the Census Bureau stopped counting them in total spending from 2022.
- **State spending is money spent. The federal Spending lens shows money agencies were allowed to commit.** The Place lens uses federal outlays, so both sides show money spent.
- **2014 is left out of the lens.** That year's file records about $6.6 billion, mostly school aid, under financial administration, so its topics do not compare with other years.
