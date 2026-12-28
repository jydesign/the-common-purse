# Tax breaks, 1996 to 2023

`history.csv` holds every item from the Treasury's list of income tax breaks, one row per item per fiscal year, in millions of dollars of that year. It is read from the "Estimates of Total Income Tax Expenditures" table in the Analytical Perspectives volume of the 1998 to 2025 budgets on [govinfo](https://www.govinfo.gov/app/collection/budget). Fiscal 2025 comes from the 2027 budget and is read by `../build_tax_breaks.py`.

- **Which edition:** each table starts two years before its edition, so fiscal 2010 is the first column of the 2012 budget. That is the latest look the list gives at any year.
- **2024 is missing:** no list for the 2026 budget was found on govinfo. The map shows a message for that year.
- **Checks:** every row's yearly amounts add up to its printed total, apart from 11 rows. In 11 editions with a table that splits companies and people, the two parts also add up to these amounts, apart from a few small items.
- **One year typed by hand:** four rows of the 2005 edition are broken across lines in the source, so they are typed into `read_editions.py`.
- **Changes over time:** the list, the names and the way amounts are estimated all change, and old years are not redone. The largest example is the rent homeowners save, which joins the list for 2004 and is below zero for 2008.

To remake the file, save each edition's tax expenditures chapter in one folder as `e1998.htm` to `e2009.htm`, `e2012.xls`, and `e2010.pdf`, `e2011.pdf` and `e2013.pdf` to `e2025.pdf`. For 2010, 2011, 2013 and 2014 that is the whole volume. Then run, with pdftotext and xlrd installed:

    python3 data/tax-breaks/read_editions.py that_folder data/tax-breaks/history.csv
