# Working on this project

For any person, AI assistant or tool picking this up. Everything needed to continue is in this repository.

## Read first

1. [README.md](README.md): what it is, how to run it, rebuild the data and host it.
2. [CONTEXT.md](CONTEXT.md): the goal, how it grew, why each design choice was made, and how the numbers work. Read it before changing a view, because many odd-looking choices are deliberate.
3. [UPDATING.md](UPDATING.md): where each source comes from, when new data appears, and the steps to bring it in. Checks are due every April and October.
4. [Open issues](https://github.com/jydesign/the-common-purse/issues): work that is ready to pick up.

## Rules to keep

- **Real proportion.** Circle area is dollars, at one scale per view. Never enlarge something small to make it easier to see.
- **No invented narrative.** Say what the data shows and what it cannot show. Do not take a political side, suggest a trade ("this could pay for that"), or name individuals.
- **Be open about gaps.** Every lens has a "What this lens leaves out" section. A year with no usable data shows a message, never a guess or a silent skip.
- **Do not count money twice.** Grants, tax credit refunds and payments the government makes to itself are the usual traps. CONTEXT.md says how each is handled.
- **Plain language.** "Lowest 20%", not "first quintile". Full sentences, no jargon, no dashes used as punctuation. Lead with the question a visitor has.
- **Important things must be easy to find.** Controls read from top to bottom, and each row decides what the next one holds.
- **Never loosen a check in a build script** to make it pass. Find out why it failed.
- **This repository is public.** Keep out names, email addresses, private links, keys and conversation text.

## How it is built

One page with no build step and no framework: `index.html` holds the markup, styles and script, and loads `budget.json`. It uses d3 from a CDN and the Figtree font from Google. Icons are Lucide paths in the `ICON` constant.

`budget.json` is generated. Do not edit it by hand. The README's commands rebuild it, and with the files in `data/` the result is identical to the one here. The survey step is the exception: it needs a large download, and is only for bringing in a new survey. The study figures behind Definition are the only data typed into the page (`LAB`).

The script in `index.html` is divided by comment headings. To find your way:

| Part | Where to look |
|---|---|
| Spending, Yearly vote, Source, People | Drawn on the canvas: `build`, `layout`, `draw`, `panel`, `go`. `side`, `voteOn` and `split` say which view it is |
| The other views | Each is a layer over the canvas. `labOn` says which one is open: `lab` (Definition), `own` (Wealth), `place` (States), `whole` (Whole), `brk` (tax breaks). Each has its own open, draw and panel functions |
| Addresses such as `#ohio` | `route` reads them, `setHash` writes them |
| Heading, question and options | `head` |
| Year, play and compare | the "time" section |
| Home page | `openStart`, `closeStart`, and the `#start` markup |
| Reset | `changed`, `resetView`, `freshAll`. A new setting must be added to these |
| Phone switch | `pane` |
| Years | `DONE` is the last finished year and `ASKED` is the request year |

The page follows light and dark mode, and must work at 390 pixels wide. Keep body text at 13 pixels or more.

## Making a change

1. For a new view or a larger layout change, make a quick mockup with real numbers first and agree on it before building.
2. Run the page from a local server, as the README shows. Opening the file directly does not work.
3. Run the [checks](tests/README.md), then look at the pictures they can save.
4. If the change alters what the page does or why, update README.md and CONTEXT.md in the same commit. Refresh `screenshots/` if they no longer match.
5. Commit to `main`.
6. The website is not connected to this repository. The owner uploads `index.html` and `budget.json` together by hand, so say when a change needs uploading.
