# Temperature data for the README

These four UTF-8 files supply the Python dashboard images and can also be imported into Power BI. They are derived from [reviewed results](../../climate/results/). The source archives remain in their original locations. Never edit these CSVs by hand.

| File | One row per | Coverage and interpretation |
|---|---|---|
| [annual.csv](annual.csv) | Year | 1948–2024. The first provincial change is in 1949. The eight-station mean covers 1949–2020. |
| [decades.csv](decades.csv) | Pair of calendar decades | Six pairs, from the 1960s versus the 1950s through the 2010s versus the 2000s. |
| [rolling.csv](rolling.csv) | End year of the later ten-year period | 1967–2024. Adjacent rows share 19 years. |
| [seasons.csv](seasons.csv) | Pair of calendar decades and season | Six pairs for each season. Winter is December through February, labelled by the year of February. |

## Cleaning and release priorities

1. Verify the source and scope first. Match the [register](../../climate/sources.csv), snapshot hashes, station or grid identifiers, units and dates. Retain source flags and distinguish estimates from observations. Resolve conflicts before using affected records.
2. Check keys, coverage and types. Investigate duplicates or missing years at the source. Keep negative readings, true zeros and unusual temperatures. Never turn unavailable values into zero or fill gaps to complete a decade.
3. Match periods and geography. The station mean gives eight sites equal weight. Provincial changes use area weights. Use complete adjacent periods and subtract earlier from later before rounding. The 1950s supply the starting comparison. The unfinished 2020s are excluded from calendar comparisons.
4. Rebuild with the [release commands](../../research/reproduce.md). Check row counts, missing values, signs and extreme values against the reviewed tables. Investigate any changed historical records and document the decision before renewing hashes.
5. Review images at full and phone widths. Confirm dates, units, labels and source links against these files and the underlying results. Withhold any unsupported finding.

## Chart settings

Import years as whole numbers, season as text and temperatures as decimal numbers. Keep blanks as nulls. All temperatures are in °C. The suffix mean_c denotes an absolute mean. The suffix change_c denotes a difference. Use one row per mark with no summation across periods. Filter the heatmap by season and later start year. Use the later end year on the rolling chart. Each annual change refers to the preceding calendar year.

The eight-station dashed line uses the current year and nine previous complete years. Colour direction and signed labels together distinguish warming and cooling. To reproduce the graphics, run the input builder followed by figures.py as described in the release guide.
