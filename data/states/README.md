# State data

The data behind the States and Whole lenses. `data/build_place.py` turns it into dollars per person for States, adds up all three levels of government for Whole, and puts both in `budget.json`.

Each JSON file holds one state's government finances for 2012 to 2024, from the Census Bureau's [Annual Survey of State Government Finances](https://www.census.gov/programs-surveys/state.html). To rebuild all 50:

    python3 data/build_state.py data/states

## What was checked

- Spending, federal grants and revenue each add up to the Census Bureau's own totals, for all 50 states in all 13 years. The script stops if they do not.
- Every state was searched for single years that break from the years on both sides, for large amounts that vanish for a year, and for years that copy the one before. The first and last years have only one neighbor, so they are checked less well.
- Total 2024 spending matches a second Census file, the State and Local Government Finances public use file, for all 50 states. That file combines the natural resources items into groups.

## Years shown as "No usable data"

The timeline still stops at these years, with a message in place of the state's circles.

| State | Year | Why |
|---|---|---|
| Alaska | 2019, 2022 | No state aid to schools recorded, against about $1.2 billion in the years around them |
| Massachusetts | 2014 | About $6.6 billion, mostly school aid, recorded under financial administration |
| Nevada | 2013 | Most amounts are copies of 2012 |

Other jumps were kept, because they could be real. Many are in 2021, when pandemic aid arrived. Some of Hawaii's money seems to change headings in 2014 and 2022.

## Gaps to know about

- **It is the state government only.** Cities, towns and counties are not included, except as money the state sends them. `build_place.py` estimates what they spent from their own money in 2024 from `24statetypepu.zip`, as a range, because a state and its local governments report different amounts of state aid ($14.9 billion and $12.2 billion in Massachusetts). The local side is a survey estimate.
- **It stops at fiscal 2024.** The federal side runs to the 2027 request.
- **It shows purposes, not programs.** From 2022, health coverage and cash help are reported as one "welfare" amount, so Medicaid cannot be separated from the rest.
- **Federal grants are matched to purposes approximately.** Some grants are not tied to any purpose and are kept in `federal_other`.
- **Federal grants are already in the federal circles.** Adding state and federal totals together would count them twice, so the lens takes grants out of the state side before it adds the two.
- **Pensions and unemployment benefits are kept apart** in `trust`, because the Census Bureau stopped counting them in total spending from 2022.
- **State spending is money spent. The federal Spending lens shows money agencies were allowed to commit.** The States lens uses federal outlays, so both sides show money spent.
- **State-run liquor stores are kept apart** in `liquor`. 16 states recorded some in 2024, and they mostly buy stock and sell it again. The Census Bureau does not count them in general spending.
- **Grants can exceed spending on a topic in some years,** mostly for housing. The lens caps the shaded part at the whole circle.
