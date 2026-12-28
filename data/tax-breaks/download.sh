#!/bin/sh
# Download every edition that read_editions.py needs: sh data/tax-breaks/download.sh a_new_folder
# Chapter numbers move from year to year, so each address is written out.
set -e
mkdir -p "$1"; cd "$1"
gov=https://www.govinfo.gov/content/pkg
get() { echo "$1"; curl -fsSL -o "$1" "$2"; }
for x in 1998:3 1999:3 2000:5 2001:5 2002:5 2003:5 2004:5 2005:9 2006:9 2007:9 2008:9 2009:8; do
  y=${x%:*}; get "e$y.htm" "$gov/BUDGET-$y-PER/html/BUDGET-$y-PER-${x#*:}-3.htm"
done
# these four have no separate chapter, so this is the whole volume
for y in 2010 2011 2013 2014; do get "e$y.pdf" "$gov/BUDGET-$y-PER/pdf/BUDGET-$y-PER.pdf"; done
get e2012.xls "$gov/BUDGET-2012-PER/xls/BUDGET-2012-PER-1-1-1.xls"
for x in 2015:6-3 2016:6-3 2017:5-3 2018:6-3 2019:6-3 2020:4-6 2021:5-3 2022:5-3 2023:5-3 2024:5-5 2025:5-5; do
  y=${x%:*}; get "e$y.pdf" "$gov/BUDGET-$y-PER/pdf/BUDGET-$y-PER-${x#*:}.pdf"
done
get e2026.xlsx https://home.treasury.gov/system/files/131/Tax-Expenditures-FY2026.xlsx
