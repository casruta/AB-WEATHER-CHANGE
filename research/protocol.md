# Alberta climate research protocol

We ask whether Alberta is warming, how often each year is warmer than its predecessor and whether rainfall, drought and weather extremes have changed. Readers should be able to distinguish a provincial estimate from the experience at a particular station. This is a study of observations. It cannot establish causes or forecast accuracy.

## Decisions made before fitting trends

Use federal or Alberta observations and official boundaries. Preserve the release, locator, retrieval details, units, quality indicators and SHA-256 hashes. Keep raw station subsets or, for large archives, a versioned retrieval and extraction procedure. Hold differing snapshots for review. Verify that each observation has a unique time and geographical key. Never fill a missing amount with zero. Report measured traces according to source conventions. Reject incomplete sums.

The primary family consists of six two-sided tests at 5% familywise error. Use the harness Holm correction, keeping a probability of one for any unavailable test. These are the six outcomes.

1. Estimate the annual mean temperature trend for the Alberta area from the full CanGridT V4.1 monthly record, expected from 1948 through 2025.
2. Estimate the annual total precipitation trend from CanGridP V2, expected from 1949 through 2023. This includes snow expressed as water.
3. Estimate annual rainfall in millimetres for the fixed panel of sites with separate adjusted daily rain records.
4. Measure mean rain per day receiving at least 1 mm at those sites. Calculate the mean within each station first.
5. Count days receiving at least 20 mm of rain at those sites.
6. Find each site's longest uninterrupted run below 1 mm of total daily precipitation within the year.

Use the full comparable years supplied by each release. Preserve the Edmonton 2026 comparison through December 13 separately. Extending all series to a common end year by combining different sources could create artificial changes. For station rain, use the longest shared uninterrupted window with at least five complete stations identified in the coverage audit. Give each equal weight and disclose clustering. These are local estimates. Use a longer individual record as a sensitivity check. A change in the station mix is a separate finding. Calculate provincial estimates with fixed area weights. Compare north (56° N and above), central (53° to below 56°) and south (below 53°). These are latitude bands. Never infer province-wide rain from total precipitation or a handful of stations.

## Estimation and challenges

Fit annual linear slopes per decade with an intercept. Report the number of warmer, colder and tied year pairs from unrounded data. Use the calendar year as the unit of analysis. For approximately stationary residuals use 1,999 circular block resamples, seed 2026, with block length rounded from the cube root of the number of years. Show approximate individual 95% intervals. Check residual persistence, changes in variance, alternate blocks, alternative starts, equal-length intervals, median pairwise slopes, influence of each year and station or region, and historical revisions. Compare estimates against independent calculations. Consider serial dependence, sparse counts and changes to instruments or interpolation before interpreting a test. Examine trend acceleration separately with a quadratic term. Describe associations using overlapping periods after accounting for time.

Classify incomplete or incompatible measures as withheld. Treat a direction as inconclusive if the adjusted test or primary interval fails to distinguish it from zero. Qualify supported trends sensitive to omissions, alternative methods, periods, dependence or limited coverage. Call a result robust only if it survives those challenges. Display alternate results even if they reverse the headline. Keep extreme readings unless the source establishes an error. Publish baseline values alongside relative changes. Never report temperature growth in percent.

## Secondary questions

Report seasonal and local trends, hot days (maximum at least 30 or 35 °C), cold nights (minimum below −20 or −30 °C), frost, thaws, temperature swings, spells, snowfall water equivalent, rain share, dry runs, concentration in the five wettest days and drought coverage. Test changes in intensity against 10, 30 and 50 mm thresholds. Use 1961–1990 to establish historical context where possible. Show how recent alternatives and the Edmonton 2000–2024 reference affect interpretation. Treat these analyses as exploratory. A snow-water measurement alone cannot establish snow depth. Withhold province-wide trends in hail, tornadoes, freezing rain, wind and blizzards without a comparable observation and reporting history. Do not infer evaporative drought without a validated water balance.

## Review and delivery

Use the [tool selection guide](../docs/TOOL_SELECTION.md). Prefer existing pandas, NumPy, SciPy and Matplotlib for tables, calculation checks and figures. Use specialist readers and geographical libraries only to decode government grids and estimate area. Check geographical support against official boundaries. Keep expensive raw retrieval separate from offline review. Test released numbers and all figures, investigate contradictory interpretations, then run the [reader procedure](../docs/AGENT_WORKFLOW.md). Store chart data, calculations, revisions and limitations beside the report. Rebuild from clean inputs and run automated checks on pull requests and main.

## Coverage decision after the download audit

The V4.1 temperature download repeatedly returned HTTP 503 during extraction. We used the full V4.0 release through 2024. We did not splice a 2025 value into the series. The primary rainfall comparison runs from 1961 through 2003 because those are the longest uninterrupted years for five eligible stations. The 1949–2020 extreme temperature panel includes ECCC estimates for missing daily data. The drought maps support a descriptive review for 2003–2025 with gaps in classification.
