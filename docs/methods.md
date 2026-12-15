# How to reproduce the Edmonton weather report

The [source register](../sources.csv) lists 117 station exports, including the six earlier files retained for comparison. Each entry specifies the observation period, station and climate identifiers, units, retrieval date, original URL, saved file and SHA-256 checksums. The [federal daily directory](https://dd.weather.gc.ca/today/climate/observations/daily/csv/AB/) can change. The archived bytes define this release.

## Which observations count?

The clean CSV includes nine stations across its history. Six contributed in 2026. We verified the six current exports through December 13, the 2025 airport file and all 104 annual files for the four long-running stations from 2000 through 2025. Other older station records remain outside this audit and the published comparisons.

Blatchford (27214), International CS (27793), Stony Plain (1870) and Stony Plain CS (27492) provide the temperature series. We use daily means as reported. Each available station and day carries one vote. A November 1 reading at Blatchford is compared with available November 1 readings at Blatchford from 2000 through 2024. We subtract that historical mean before averaging the differences. This uses 27,870 historical readings for the 2026 comparison. We report changes in degrees Celsius because the zero point of this scale is arbitrary. The direct comparison with 2025 keeps only station and date pairs observed in both years.

Edmonton Intl A (50149) is a separate station from International CS. Only 50149 provides complete airport snowfall over both 347-day windows. We subtract 89.6 cm from 81.4 cm and divide that difference by 89.6 cm to calculate the percentage change. We retain flagged traces as reported zeros. We withhold a total if a day is missing. Total precipitation includes the water equivalent of snow and is measured in millimetres. The supplementary comparison tables show daily means even when a field name includes “Total”. Their Delta column subtracts the matched historical mean in the same units. Check the number of observations before interpreting any comparison.

The [diagnostic plots](../Data%20Analysis/plots/) describe daily patterns, extremes and annual averages using the original analysis script. The matched report tables answer the questions in the README. The [earlier report](https://github.com/casruta/Alberta-Weather-/blob/c1097218f93256c663295db5cdd228e5140ed645/README.md) and February exploratory files predate this review.

The [chart audit](readme-visualization-audit.md) lists the additional diagnostic views and explains their comparison periods. The [outlier review](2026-outlier-audit.md) checks unusual readings against the station exports.

## What changed in the records?

We compared the [previous clean file](https://github.com/casruta/Alberta-Weather-/blob/c1097218f93256c663295db5cdd228e5140ed645/Clean%20Data/edmonton_weather_clean.csv) with the December 14 exports. Across 37,988 station dates for the four historical series, [3,987 fields on 1,246 dates](../report/history_changes.csv) differed. Of those fields, 142 gained a value, 66 became blank and 3,779 changed numerically. For example, the January 1, 2015 Stony Plain snowfall changed from 15.4 cm to 5.0 cm. The cause is unknown. We used the current archived exports consistently. Holding the 2026 sample fixed, the estimated temperature difference moved from 1.078920 °C to 1.083271 °C.

The six 2026 files added 35 station dates since December 6. The overlapping measurements and individual measurement flags agreed. At Stony Plain UA the general quality symbol differed on 111 dates between the two download formats. Both original files remain available. We cannot establish what caused the symbol change. The cleaned table omits dates with every measurement missing. The archive preserves those rows and all source flags.

## Reproduce the release

Use Python 3.12 at the repository root. The existing pandas pipeline handles station and date matching. The independent audit uses the Python standard library to check the source rows. No network connection is needed after installation.

```bash
python -m pip install -r requirements.txt
python -B refresh_weather.py --source-archive "Clean Data/2026_eccc_sources.zip" --history-archive "Clean Data/history.zip" --output-dir /tmp/weather
python -B -m unittest discover -v
python -B docs/tools/check_release.py
python -B weather_report.py
MPLBACKEND=Agg python -B report_charts.py --output /tmp/weather/report
MPLBACKEND=Agg python -B "Data Analysis/data_analysis.py" --output-dir /tmp/edmonton-weather-plots
```

The [workflow](../.github/workflows/weather.yml) compares the four rebuilt CSVs byte for byte. Rendering uses Inter and JetBrains Mono when available. Set WEATHER_FONT_DIR to a directory containing those TTF files to reproduce the published typography. The fallback fonts can change the appearance.

## Review the next update

1. Run `python refresh_weather.py --through YYYY-MM-DD --output-dir validation-output` with a completed Edmonton date. Retain the previous archive. Compare overlapping values, flags, missing days and changes in coverage before replacing any file.
2. Check both years for identical snowfall coverage. Recheck station identities and any historical revisions. Preserve earlier exports, log each changed field and update the source register. The report code targets 2025 and 2026. Review the year pair and leap days before a year change.
3. After accepting the candidate tables, run `python weather_report.py --write` and `MPLBACKEND=Agg python report_charts.py`. Regenerate the diagnostic plots. Check both endpoints, units, signs and dates against the raw rows before revising the README and release tests.
4. Repeat the [reader review](AGENT_WORKFLOW.md) and record the answers in [the review notes](../report/reading.md). Update the approved caption phrases and SHA-256 values in review.json only after resolving discrepancies. Run all checks again. A file hash confirms which version the reviewers saw. It cannot evaluate the meaning of a sentence.
