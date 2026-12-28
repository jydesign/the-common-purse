# Context

## The goal

Most people never see the federal budget in proportion. This project takes the core idea of the *Death and Taxes* poster, circles sized by dollars, and asks what it could do if it moved: open up, play through time, and answer the next question a viewer has.

The rules it tries to keep:

- **Real proportion.** If a topic is tiny beside Defense or Medicare, it stays tiny and you zoom in. That is part of the point.
- **No invented narrative.** Show what the data shows, say what it cannot show, and leave the judgment to the viewer.
- **Plain language.** Labels say "Lowest 20%", not "first quintile".

## The name and the lenses

"The Common Purse" is money that belongs to everyone. It leaves room for state data, and does not take a side. The tagline, "Public money through different lenses", describes how the project works: the same dollars look different depending on where you stand.

- A **lens** is a view with its own question. Scale, time and compare are tools that work through the lenses, not lenses themselves.
- Every lens has a section called "What this lens leaves out". A lens can suggest a slant, so each one is open about its limits.
- Wealth is background. It is what households own and owe, not public money, and the page says so.
- State data is the seventh lens, States: how does my state compare? Massachusetts came first, then all 50. Whole is the eighth: how big is the whole purse?

## How it grew

1. The 2027 request as circles, grouped or all at once, with topic tabs.
2. Every year back to 1976, with play and compare.
3. Money in, because people ask where the money comes from.
4. Who pays, by income group, and Defense beside everything else in the yearly vote.
5. The number of people behind each income group, since shares alone felt abstract.
6. Income, taxes and what is left as one simple row, replacing shades and inner circles that confused people.
7. What counts as income, to look at the claim that the very rich pay little tax.
8. What households own and owe, and how that compares by wealth group, by race and ethnicity, and between single women and single men.
9. Controls reordered so each row decides what the next one holds.
10. Renamed The Common Purse, with the views reorganized as six lenses. It was called Federal budget in circles before.
11. States (first called Place), a seventh lens, starting with Massachusetts beside the federal government.
12. All 50 states, with a picker on each side, so two states can also sit side by side.
13. The whole purse, all three levels of government together, after a review of what was still missing. The same review moved the opening year, moved Definition, and gave tax breaks a size.
14. Tax breaks beside spending, for 2025, as a switch inside Spending.
15. A home page with one tile per question, because a newcomer had no obvious place to start among eight lenses.
16. A Reset button in every lens, and separate full-height views for circles and details on phones, before going live.
17. Tax breaks for every year from 1996 to 2025, with a timeline.
18. A line on the home page saying when the data was last checked, plus browser checks and [AGENTS.md](AGENTS.md), so anyone can continue from this repository alone.

## Design decisions

- Home leads with questions, not lens names, since "Source" or "Definition" means little to a newcomer. Each tile's picture is drawn from the data at its own scale. Tax breaks get a tile because they are hard to find inside Spending. The state picker opens a state directly. Money out comes before Money in, as in the top row: it is the question people are most likely to arrive with, though that has not been tested.
- The bare address opens home, and `#spending` opens Spending. A link to any view skips home. The logo and the Back button both return to it. There is no guided tour, since the tiles do that job.
- Reset sits beside the question in every lens and appears only when the view differs from how it opens. It clears the year, comparison, search, zoom, open circles and topic. In States it keeps the chosen states, since those are the question being asked. It is not on the home page, where every tile opens its view fresh instead.
- On phones, circles and details take turns at full height, with a switch at the bottom. Sharing the screen left about 50 pixels for the details on an iPhone 12 Pro. Making the page scroll was the other option, but dragging on the circles already moves the map, so the two would fight. The Details button names whatever was tapped.
- Federal first, states later. Grouping by purpose (18 topics) rather than department should make states easier to compare.
- Circle area equals dollars, always at one scale. Small topics stay tiny and you zoom in, on purpose.
- Two views: Grouped (open circles by double-clicking) and Every circle.
- Controls read top to bottom: the lens, then its question and options, then the topic tabs that belong to it.
- Topic tabs zoom in and dim the rest. Solid colors mark families of topics. Icons are Lucide.
- The Yearly vote lens shows only what Congress votes on each year, close to the poster's main map.
- Timeline from 1976 to 2027 with play. Compare with the year before, 10 years before, or a set year: blue grew, orange shrank, dashed outline is the earlier size.
- Amounts are in 2027 dollars by default.
- The page opens on 2025, the last finished year, because the first thing people see should be money that was really committed. The 2027 request has its own button by the timeline.
- Definition sits beside Wealth under Households, not under Money in, because it rests on one study and ranks people by wealth.
- Where two lenses use different numbers or rank people differently, the line under the question says so, not only the side panel.
- Tax breaks are named near the top of the Spending panel, with a link to the full note. At the bottom of the panel alone, nobody found them.
- With tax breaks, over time: one dollar scale holds for every year, and each topic keeps the space its largest year needs, so nothing moves while it plays. Inside a topic, circles are packed again each year at that same scale.
- With tax breaks: each topic is split in half, solid for paid out and paler for tax breaks, all at one dollar scale. It is a switch in Spending, not a ninth lens. There is no overall total or hub, because the Treasury gives none: the breaks affect each other.
- Tax breaks by purpose belong to Spending; who gets them belongs to People, and the two views link to each other. Taxes in People are already after tax breaks, so a note explains that and no circle is added, which would count them twice.
- In that view housing aid moves from Income support to Homes and rent, so homes do not look more lopsided than they are. Untaxed rent on an owner's own home is on the official list and is the largest item there, so the panel explains it.
- Whole lens: federal, state and local spending in 2024, the only year with all three levels in the files. By government or by topic, at one scale. A dollar belongs to the government that raised or borrowed it, so grants stay in the federal circle (the paler part) and state aid stays with the states.
- Spending and Source share one dollar scale. Source is revenue by source plus borrowing.
- The People lens shows who pays: eight income groups, 1979 to 2023. One row, lowest to highest, in one color. A switch sizes the circles by income, taxes paid, or what is left after taxes and aid, all at one dollar scale. An earlier version used shades and an inner outline, which was hard to read. Wealth is a separate strip in the side panel because it ranks households differently.
- Left means income plus aid minus federal taxes. Aid includes health coverage at its cost to the government, so it is not cash. State and local taxes are not subtracted.
- Each income group shows one dark dot per million adults and one pale dot per million children under its circle. Names are Lowest 20% up to Top 1%, replacing "fifths". Panels add households, children, people 65 or older, and the average household's income, aid, taxes and remainder. This view uses its own fixed dollar scale, shown in the corner key, so the grid stays still through the years.
- Definition lens, experimental: federal income tax per $100 of reported income, or per $100 of all gains including unsold ones, by wealth group. Six pairs of figures from Fox and Liscow, Table 1 (2004 to 2022 averages), typed into index.html as LAB. They were checked against Table 1 of the October 2024 draft; a later draft may differ. No named people. The panel says what it cannot show and what data would make it accurate.
- Wealth lens: homes, stocks and private businesses, retirement, everything else, and debt. Split by wealth, by race and ethnicity, or by couples, single women and single men. Shown per $100 owned, at true size for the average household, or as debt up close. Yearly from 1989 by wealth and race; every three years for women and men, debt detail and typical households, which come from the survey.
- States lens: one state's circles beside the federal ones, in matching topic colors, at one scale of dollars per person. The paler part of a state circle is federal grants, so the two sides do not simply add up. People will add them anyway, so the lens does it for them: state spending, less grants, plus the federal national average. It is called spending per person, never a tax bill, and the panel says what it misses. Federal amounts are net outlays here, and federal rent help is placed with housing.
- The logo is drawn to scale, like everything else. The large circle is all state spending in 2024, its paler part is the 33.5% covered by federal grants, and the dot is transportation, 7% of the same spending. It avoids drawing a purse, coin or lens. Other concepts are kept in `design/logo-concepts/`.
- Every state uses the same dollar scale, so switching states never changes what a circle's size means. Two states side by side share a larger scale than a state beside the federal government.
- States divide work with their towns differently, so rankings of state spending alone can mislead. The panel says so, and state comparisons also give a rough 2024 range that includes what cities and towns spent.
- Years whose file cannot be compared are never patched or silently skipped. They stay on the timeline with a message where the circles would be, and play pauses longer there, so a gap in the data does not look like a bug: Alaska 2019 and 2022, Massachusetts 2014, Nevada 2013. State-run liquor stores are kept out of spending.
- Gender is shown for single people only, because wealth is recorded by household. Race is shown for wealth only, because the IRS does not collect race or ethnicity. Household debt and interest are never added to taxes, and are kept apart from federal borrowing.
- No circle for a wealth tax, because any size would mean inventing a rate. The page says so and leaves the judgment to the viewer.
- Yearly vote can be arranged as Defense beside everything else, with two lines on the timeline. The page says "equals" and "share", never "could pay for".

## How the numbers work

- Figures are budget authority: what agencies may commit, not what they spent. Through 2025 is actual, 2026 is an estimate, 2027 is the President's request, not law.
- Payments the government makes to itself are removed so they are not counted twice. Foreign customers' arms-sale deposits are netted against that fund.
- Premiums, fees and cancelled funds are not subtracted from circles. For 2027 the circles total $8.94 trillion and the official net is $8.35 trillion. The build script prints this reconciliation for every year.
- Money in adds up to actual spending ($8.09 trillion in 2027), so it does not equal the money out total. Borrowing is the yearly deficit; 1998 to 2001 had none.
- Who pays: dollars are published averages times households times shares, moved from 2023 to 2027 dollars with the GDP price index. It covers income, payroll, company and excise taxes only, so it totals less than all revenue.
- Defense and everything else counts only yearly-vote money. In 2027 another $396 billion for Defense sits outside it.
- The whole purse is $10.52 trillion in 2024 dollars: 64% federal, 20% state, 16% local. States report sending $871 billion to local governments, which report receiving $744 billion. The states' figure is used. The other would add about 1%.
- For 2025, tax breaks are the 175 items in Table 10-1. For 1996 to 2024 they come from the same table in each year's budget two years later (`data/tax-breaks`), and are matched to the 2025 wording in `build_tax_breaks.py`. 2024 comes from the Treasury's own workbook. A year with no list would show a message. Old estimates are never redone, so jumps can come from the list, the law or the economy, and the panel explains the largest. The build script checks each row's sum and matches it to Table 10-2. Only income tax is counted. Credits that pay refunds appear on the paid side for the refund part (Table 10-4), so nothing is counted twice. Two items estimated below zero are left out.
- Renamed or merged accounts can look new or gone. Military detail is thin before 1984.

## Keeping it current

Twice a year, in mid-April and mid-October. [UPDATING.md](UPDATING.md) has the sources, dates and steps.

## Ideas

Work that is ready to pick up is tracked as [issues](https://github.com/jydesign/the-common-purse/issues). These are looser ideas that are not:

- Next in line: "About the same size" as a short side-panel list, with no suggestion of a trade.
- Parked: personal tax view; moving money between buckets.
