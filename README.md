# UK Airport Punctuality Analysis, 2023-2025

An Excel analytics project built from 36 months of UK Civil Aviation Authority (CAA) punctuality statistics for the UK's 8 busiest airports: Heathrow, Gatwick, Manchester, Stansted, Edinburgh, Luton, Birmingham and Bristol.

It asks: how reliable are these airports, how has that changed, when and where does performance break down, and which differences are real rather than noise?

![Dashboard](images/dashboard.png)

## Headline findings

| | |
|---|---|
| **Network on-time rate** | 61.8% (2023), 65.1% (2024), 71.6% (2025), while flights grew 6.5% |
| **Average delay** | 21.9 minutes (2023) down to 15.7 minutes (2025) |
| **Cancellation rate** | 1.56% (2023) down to 0.92% (2025) |
| **Who improved** | Statistically reliable at 6 of 8 airports (paired t-test by calendar month). Not at Manchester or Birmingham, which were also the two fastest-growing airports (only 8 airports, so a lead rather than a conclusion) |
| **Seasonality** | Lowest in July (53.7% on time), highest in February (77.3%). Jun-Sep ran 12.5 to 16.8 pp below the rest of the year in every year |
| **Cancellations** | Spike in individual months rather than following a calendar pattern: the worst calendar month differs every year (Aug 2023, Dec 2024, Mar 2025), and single airport-months reach 4.6%. The data shows that it happened, not why |
| **Chartered flights** | Less punctual than scheduled at all 8 airports, but only 2.6% of flights |

## What is in the workbook

`UK_Airport_Punctuality_Analysis_2023-2025.xlsx` has 13 sheets: README, **Dashboard** (dropdowns for airport and period), Findings, Airport_KPIs, Seasonality, Monthly_Trend, Statistics, Sched_vs_Charter, Pivot_Analysis, QA_Checks, Clean_Data, Raw_Data and Dash_Calc.

- Every analytical number is an Excel formula (28,000+) or a PivotTable on the same data, and traces back to `Raw_Data`, the CAA figures exactly as published.
- All rates are flight-weighted: counts are derived and summed first, then divided. Percentages are never averaged.
- `Pivot_Analysis` has three PivotTables on the `tblClean` table, using calculated fields for the ratios: an airport league table by year, an on-time heat map by month and airport, and delay and cancellations by quarter. Their totals agree with the formula sheets (for example 66.3% on time and 4,405,382 flights overall).
- `QA_Checks` runs 62 live checks: structural tests, a reconciliation of the monthly sums to the CAA's own annual files, and an independent recalculation outside Excel that matches to six decimals.

## Method in brief

1. **Source.** CAA "Punctuality Statistics - Summary Analysis", 36 monthly files plus 3 annual files used only for reconciliation.
2. **Scope.** The 8 busiest airports by 2024 flights, from the same dataset (Glasgow is 9th, with 66,636 flights against Bristol's 71,134). All three row types per airport are kept, but each formula filters on one to avoid double counting.
3. **Clean.** A Python script consolidates 39 CSVs (two title rows, a blank spacer column and a trailing blank row each). Excel formulas then convert text periods to dates and 0-100 percentages to 0-1, and derive flight counts per delay band.
4. **KPIs.** On-time rate (within 15 minutes of schedule or earlier, the CAA definition), average delay, cancellation rate, over-60-minute delays, disrupted flights.
5. **Analysis.** SUMIFS on named ranges, INDEX/MATCH, SLOPE/RSQ, paired t-tests (`TTEST`, `TINV`).

## Repository layout

```
UK_Airport_Punctuality_Analysis_2023-2025.xlsx   the deliverable
images/dashboard.png                             dashboard screenshot
data/raw_combined.csv                            864 rows: 8 airports x 3 row types x 36 months
data/annual_reference.csv                        the CAA's annual totals, used for reconciliation
scripts/build_dataset.py                         consolidates the CAA CSVs
```

To regenerate the combined dataset from the CAA's monthly files (Python 3 with pandas):

```
python3 scripts/build_dataset.py <folder containing 2023/ 2024/ 2025/ CAA CSVs> data
```

Python is used to consolidate the source files and to cross-check the workbook. All analysis and presentation is in Excel.

The PivotTables on `Pivot_Analysis` were built by hand in Excel on `tblClean`, with Row_Type filtered to "All flights" and three calculated fields: `OnTime_Rate = OnTime_Flights / Total_Flights`, `AvgDelay = Delay_Minutes_Total / Flights_Matched` and `Cancelled_Rate = Flights_Cancelled / Total_Flights`.

## How this was built

I used an AI assistant for parts of this project, mainly to save time on repetitive work such as building the workbook structure and drafting formulas, and to cross-check results. I set the question and scope, chose the airports, built the PivotTables by hand in Excel, and reviewed and edited the output. The workbook also tests itself with 62 live checks, including a reconciliation to the CAA's own annual totals.

## Limitations

- The data records outcomes, not causes. There are no delay-cause codes, weather, capacity or staffing data.
- Total flights = matched + unmatched + cancelled. Unmatched flights (for example diversions) are a tiny share but are in the denominator.
- The CAA pages reviewed do not say how early flights enter the average delay. A regression on the delay-band shares is consistent with them counting as zero. This is inferred, and the CAA's figure is used as published.
- Statistical tests use 12 monthly pairs per airport, so p-values are indicative.
- "Network" means the 8 airports pooled, not a UK total.

## Data source and terms

UK Civil Aviation Authority, [UK flight punctuality statistics](https://www.caa.co.uk/data-and-analysis/uk-aviation-market/flight-punctuality/uk-flight-punctuality-statistics/), January 2023 to December 2025. The CAA requires that its statistics are referenced and may not be sold on to a third party. Definitions: [punctuality statistics notes](https://www.caa.co.uk/data-and-analysis/uk-aviation-market/flight-punctuality/uk-flight-punctuality-statistics-notes/).
