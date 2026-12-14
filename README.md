# How warm was the Edmonton area and how much snow fell at the airport in 2026?

From January 1 to December 13, 2026, **Edmonton-area temperatures averaged 1.08 °C above the 2000–2024 average** for the same stations and calendar days. Temperatures were close to those in 2025 when we compared only dates and stations with readings in both years.

**Edmonton International Airport recorded 81.4 cm of new snow**, down from 89.6 cm over the same 347 days in 2025. That was 8.2 cm less snow, a decline of 9.2%. The airport was the only station in the study with complete daily snowfall records for both periods.

These results cover part of the calendar year. They cannot tell us how much snow fell across Edmonton or over a full winter.

## Why did the airport record less snow despite more days with snow?

The airport recorded measurable snow on 41 days in 2026, up from 39 in 2025. On those days, the average amount fell from 2.30 cm to 1.99 cm. We count a day as measurable when the station reports more than zero centimetres. The station also reported traces on 39 days in 2026 and 42 in 2025. Those readings add zero to the totals.

![The airport recorded less snow in March 2026 than in March 2025 and more snow in April and October.](report/snowfall.png)

**Figure 1. Edmonton International Airport recorded 17.5 cm less snow in March 2026 than in March 2025.** Each pair of bars compares new snowfall in the same month of 2025 and 2026. The airport recorded 36.7 cm in March 2025 and 19.2 cm in March 2026. A zero means there was no measurable snowfall, although traces were possible. December covers only December 1 to 13 in both years. [Monthly snowfall and days with snow](report/snow.csv) · [Station records](sources.csv)

March alone accounts for more than the overall decline. Across all the other dates combined, the airport recorded 62.2 cm in 2026 and 52.9 cm in 2025. April and October together added 26.6 cm in 2026, compared with no measurable snow in those months in 2025.

New snowfall and snow depth answer different questions. On December 13, 2026, the airport recorded 1.6 cm of new snow. It also reported 2 cm of snow on the ground. The second reading measures how much snow covered the ground when the observer checked it. [Daily readings](Clean%20Data/edmonton_weather_clean.csv)

## How did temperatures compare with earlier years?

The average daily temperature was 5.33 °C through December 13, 2026. The historical average for the same stations and dates was 4.25 °C. For each reading, we first calculated the average at that station on that calendar day from 2000 to 2024. We then averaged the differences across 1,130 readings. [Temperature calculations](report/periods.csv)

![November was the warmest complete month relative to its historical average. March, April and June were cooler than their averages.](report/temperature.png)

**Figure 2. November 2026 was 4.70 °C warmer than the average November at the same Edmonton-area stations.** Each bar shows how far the average daily temperature in a month of 2026 was above or below the 2000–2024 average for the same stations and calendar days. Zero means the averages matched. November averaged 0.95 °C, compared with −3.75 °C historically. The December bar covers only December 1 to 13 in both periods. [Monthly temperatures and coverage](report/temperature.csv) · [Station records](sources.csv)

A different comparison answers whether 2026 was warmer than 2025. We found 1,063 pairs of daily readings where the same station reported a temperature on the same calendar day in both years through December 13. The average was 5.304 °C in 2026 and 5.348 °C in 2025. That made 2026 about 0.04 °C cooler. [Matched dates in both years](report/same_dates.csv)

For the **full 2025 calendar year**, temperatures averaged 0.88 °C above the historical average. That comparison includes the last 18 days of December, which are still missing from the 2026 record. [Full-year results](report/periods.csv)

## How much do gaps in the records matter?

Four of the six stations studied have long enough records for the temperature comparison. They reported daily means for 1,130 of 1,388 possible readings in 2026. Every day had at least one reading. Only three stations contributed after July. Days with more readings carry more weight in the main estimate.

Giving every day equal weight puts 2026 at 1.13 °C above the historical average. Leaving out one station at a time gives estimates from 0.89 °C to 1.19 °C above average. Using 2010–2024 as the comparison period gives 0.94 °C above average. These checks show how the choices affect the estimate. They cannot recover missing readings or establish a long-term trend. [Sensitivity checks](report/sensitivity.csv)

## Where can I check the data?

[Environment and Climate Change Canada](https://dd.weather.gc.ca/today/climate/observations/daily/csv/AB/) provides the daily records. We checked the four long-running stations against fresh exports on December 14, 2026. Some older values differed from the previous dataset. With the same 2026 readings through December 13, both versions of the historical records put temperatures 1.08 °C above average after rounding. The reason for the discrepancies is unknown.

- The [coverage table](Clean%20Data/2026_station_coverage.csv) shows which measurements each of the six stations reported in 2026 and when each last reported.
- The [station comparisons](Exploratory%20Data%20Analysis/2026_vs_baseline_by_station.csv) and [combined results](Exploratory%20Data%20Analysis/2026_vs_baseline_summary.csv) include other measurements, such as precipitation in millimetres.
- The [methods and refresh instructions](docs/methods.md) explain how to reproduce the results, inspect the [historical corrections](report/history_changes.csv) and review the [source records](sources.csv).
