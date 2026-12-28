# Tax breaks, 1996 to 2024

`history.csv` holds every item from the Treasury's list of income tax breaks, one row per item per fiscal year, in millions of dollars of that year. It is read from the "Estimates of Total Income Tax Expenditures" table in the Analytical Perspectives volume of the 1998 to 2025 budgets on [govinfo](https://www.govinfo.gov/app/collection/budget). Fiscal 2025 comes from the 2027 budget and is read by `../build_tax_breaks.py`.

- **Which edition:** each table starts two years before its edition, so fiscal 2010 is the first column of the 2012 budget. That is the latest look the list gives at any year.
- **2024 is from the Treasury:** the list for the 2026 budget was not found on govinfo, so it comes from the FY2026 workbook on the [Treasury's page](https://home.treasury.gov/policy-issues/tax-policy/tax-expenditures).
- **Checks:** every row's yearly amounts add up to its printed total, apart from a few in some editions, which `read_editions.py` counts. In 12 editions with a table that splits companies and people, the two parts also add up to these amounts, apart from a few small items.
- **One year typed by hand:** four rows of the 2005 edition are broken across lines in the source, so they are typed into `read_editions.py`.
- **Changes over time:** the list, the names and the way amounts are estimated all change, and old years are not redone. The largest example is the rent homeowners save, which joins the list for 2004 and is below zero for 2008.

To remake the file, download the editions into a new folder and read them. This needs curl, pdftotext, xlrd and openpyxl:

    sh data/tax-breaks/download.sh a_new_folder
    python3 data/tax-breaks/read_editions.py a_new_folder data/tax-breaks/history.csv

For 2010, 2011, 2013 and 2014 the download is the whole volume, because govinfo has no separate chapter.
