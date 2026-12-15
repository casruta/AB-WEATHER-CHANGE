# How have temperature and precipitation changed in Alberta since the late 1940s?

**Alberta’s average temperature rose by an estimated 0.31 °C per decade from 1948 to 2024.** Winter temperatures rose fastest.

**Alberta’s total precipitation showed no clear long-term increase or decrease from 1949 to 2023.** That measure includes water from snow. The records that separate rain from snow cover fewer places and years, so they cannot settle whether the whole province gets more rain today.

[Explore the calculations](climate.ipynb) · [Check the six main findings](climate/results/primary.csv) · [Read the Edmonton update](#what-happened-in-edmonton-in-2026)

## Why did Alberta’s average temperature rise despite more annual decreases than increases?

The 37 year-to-year increases in Alberta’s average temperature added up to more than the 39 decreases from 1948 to 2024. Across Alberta, the first ten years of the record averaged 0.84 °C below the 1961–1990 average. The last ten averaged 1.36 °C above it.

![An upward trend in Alberta temperatures spans years with both increases and decreases.](climate/figures/annual.png)

**Figure 1. Alberta’s average temperature rose over the long term even though 39 of 76 years were cooler than the year before.** The upper line shows how much warmer or cooler each year from 1948 to 2024 was than Alberta’s 1961–1990 average. The lower bars show the change from the previous year in °C. In 2024, Alberta was 1.69 °C above the historical average and 1.30 °C cooler than in 2023. Zero means a match with the comparison in each panel. [Annual temperatures and changes](climate/results/annual.csv)

The estimated increase in Alberta’s average temperature has an approximate 95% interval of **0.23 to 0.39 °C per decade**. Starting in 1970, 1990, 2000 or 2010 still gives a positive trend. The analysis does not establish whether warming is accelerating. [Alternative periods](climate/results/sensitivity.csv) · [Acceleration estimates](climate/results/models.csv)

### How did average temperature change at eight Alberta stations?

![The ten-year average at eight Alberta stations rises overall despite large annual swings.](climate/figures/years.png)

**Figure 2. Average temperature rose at the eight Alberta stations taken together from 1949 to 2020.** The solid line shows the mean temperature in °C with equal weight for each station. The dashed line averages ten years ending in the year shown. The stations cover only part of Alberta. [Annual values](climate/results/temperature_years.csv) · [Clean chart inputs](Clean%20Data/Temperature/README.md)

## How much did Alberta’s average temperature change from one decade to the next?

**Alberta’s average temperature rose by 0.05 °C to 0.84 °C in the six comparisons between complete calendar decades.** The largest increase came between the 1970s and the 1980s. The smallest came between the 1980s and the 1990s.

![Average temperature rose in all six calendar comparisons. Moving the dates gives 43 increases and 15 decreases.](climate/figures/decades.png)

**Figure 3. Alberta’s average temperature rose most between the 1970s and the 1980s, by 0.84 °C.** Each change compares Alberta’s province-wide gridded average with the previous ten years. The first bar compares the 1960s with the 1950s. The last compares the 2010s with the 2000s. The lower bars show all 58 pairs from 1948 to 2024. Each date marks the last year of the later period. The final value compares 2015–2024 with 2005–2014. Negative values mean cooler. [Calendar and seasonal changes](climate/results/temperature_decades.csv) · [Moving comparisons](climate/results/temperature_rolling.csv)

<details>
<summary>Compare the station and provincial values by decade</summary>

Each change in °C compares the row’s ten-year average with the one immediately above it. A minus sign means cooler, zero means no change and a dash means there is no earlier full decade. We calculate differences before rounding.

| Years | Eight stations, mean °C | Eight stations, change °C | Alberta, change °C |
|---|---:|---:|---:|
| 1950–1959 | 1.60 | — | — |
| 1960–1969 | 2.15 | +0.55 | +0.29 |
| 1970–1979 | 2.07 | −0.08 | +0.16 |
| 1980–1989 | 3.06 | +0.99 | +0.84 |
| 1990–1999 | 2.89 | −0.17 | +0.05 |
| 2000–2009 | 3.09 | +0.20 | +0.17 |
| 2010–2019 | 3.16 | +0.08 | +0.26 |

</details>

The eight-station average represents only those sites, while the provincial average accounts for the area each grid cell covers. The [eight stations](climate/temp/README.md) carry equal weight from 1949 to 2020. Their adjusted records include estimates for missing days. The [province-wide series](climate/grid/README.md) reports differences from the 1961–1990 average for 1948–2024. Subtracting two periods cancels that reference value.

The [annual](climate/results/temperature_years.csv) and [decade](climate/results/temperature_decades.csv) tables distinguish station averages from differences relative to the historical average. In these tables, `stations_mean_c` gives the station average. Columns ending in `_anomaly_c` measure departures from the historical average and `_change_c` compares successive periods. Blanks mark unavailable comparisons or observations.

### Does the choice of dates matter?

Across 58 overlapping comparisons of consecutive ten-year periods, Alberta’s average temperature rose **43 times** and fell **15 times**. We moved both start dates forward one year at a time. Neighbouring comparisons share 19 years, so they cannot count as independent tests of acceleration.

| Alberta comparison | Earlier period | Later period | Change in mean temperature |
|---|---|---|---:|
| Largest decrease | 1956–1965 | 1966–1975 | −0.49 °C |
| Largest increase | 1965–1974 | 1975–1984 | +0.94 °C |
| Latest | 2005–2014 | 2015–2024 | +0.42 °C |

In [all 58 comparisons](climate/results/temperature_rolling.csv), the start and end years identify the later period. Subtract ten from both years to get the earlier period.

## In which season did Alberta’s average temperature rise fastest?

![Winter temperatures rose faster than summer temperatures in Alberta. Seasonal precipitation estimates differ in direction.](climate/figures/seasons.png)

**Figure 4. Average temperature rose fastest in winter in Alberta, by about 0.61 °C per decade compared with 0.22 °C in summer.** Each bar estimates how much the seasonal average temperature or total precipitation changed per decade. Temperatures cover 1948–2024, with winters starting in 1949. Precipitation covers 1949–2023 in millimetres (mm) of water. Winter includes the previous December, so the four seasons together run from December to November. A negative number means a decrease. The seasonal bars show estimates only. Small changes in precipitation could reflect ordinary variation between years. [Seasonal observations](climate/grid/seasonal.csv) · [Estimated changes](climate/results/indicators.csv)

### How did the seasons change from one decade to the next?

Between the 1970s and the 1980s, Alberta’s average temperature rose by 2.36 °C in winter and 0.22 °C in summer. In the 2010s, winter temperatures fell while summer temperatures rose.

| Alberta, later decade vs. previous decade | Winter °C | Spring °C | Summer °C | Autumn °C |
|---|---:|---:|---:|---:|
| 1960s vs. 1950s | +0.67 | +0.17 | +0.61 | +0.22 |
| 1970s vs. 1960s | −0.06 | +0.89 | −0.06 | −0.15 |
| 1980s vs. 1970s | +2.36 | +0.94 | +0.22 | −0.16 |
| 1990s vs. 1980s | −0.58 | +0.29 | +0.11 | +0.19 |
| 2000s vs. 1990s | +1.33 | −1.12 | +0.15 | +0.78 |
| 2010s vs. 2000s | −0.42 | +0.79 | +0.47 | −0.34 |

The four seasons run from December to November, so the seasonal comparisons cover different dates from the calendar years. Each winter includes the previous December. Positive values mean warmer and negative values mean cooler. [Seasonal means and changes](climate/results/temperature_decades.csv)

## Does Alberta get more precipitation now?

![Alberta’s annual precipitation varied widely around a nearly flat fitted line.](climate/figures/precipitation.png)

**Figure 5. Alberta’s annual precipitation varied considerably from 1949 to 2023 without a clear long-term trend.** The solid line shows each year’s total in millimetres (mm), including the water in snow. The dashed line estimates a decrease of 0.52 mm per decade. The approximate 95% interval runs from a decrease of 5.00 mm to an increase of 3.64 mm per decade. Both directions remain plausible. [Annual provincial observations](climate/grid/annual.csv) · [Trend estimates](climate/results/primary.csv)

Warmer years tended to be drier in Alberta, but the comparison cannot tell us why. After accounting for the passage of time, a year that was 1 °C warmer was associated with about 12 mm less precipitation on average. This relationship cannot predict how much rain will fall in the future. [Analysis of overlapping years](docs/diagnostics.md)

## Where did temperatures and precipitation change?

![The temperature estimates show warming throughout Alberta. The precipitation estimates show increases in some areas and decreases in others.](climate/figures/maps.png)

**Figure 6. Temperatures rose in northern, central and southern Alberta, while precipitation trends differed across the province.** The left map shows temperature changes in °C per decade from 1948 to 2024. The right map shows changes in total precipitation in mm per decade from 1949 to 2023. Zero means no fitted change. Each colour represents a local estimate. The maps cannot establish whether each local trend is statistically reliable. [Map values](climate/grid/map.csv) · [Regional estimates](climate/grid/sensitivity.csv)

The fastest temperature rise was in northern Alberta at and north of 56° N, at an estimated 0.35 °C per decade. From 53° N to just below 56° N it was 0.29 °C, and south of 53° N it was 0.26 °C. We weighted the 7,021 grid cells by the area each represents. [Boundaries and methods](climate/grid/README.md)

## Did rain become heavier or more frequent?

The five stations with continuous daily records from 1961 to 2003 cannot establish a recent rainfall trend for all of Alberta. This was the longest shared period we found. Two stations are near Edmonton and none are in the far north.

![The five stations show large swings in annual rainfall and in the average amount on rainy days.](climate/figures/rain.png)

**Figure 7. The average across five Alberta stations showed no clear trend in annual rainfall or the amount that fell on rainy days from 1961 to 2003.** The upper panel shows total rain in millimetres (mm). The lower panel averages only days with at least 1 mm of rain. Each station has equal weight. Dashed lines average the latest ten years, including the year shown. [Station averages](climate/results/annual.csv) · [Daily rainfall methods](climate/rain/README.md)

At the five stations, days with at least 1 mm of rain averaged 46.1 per year in 1961–1970 and 46.9 in 1994–2003. The average number of days reaching 20 mm fell slightly from 3.12 to 2.94. The evidence is inconclusive for both heavy rain days and the longest annual stretch with less than 1 mm of total precipitation per day.

At the five stations, rain’s average share of the water from rain and snow rose from 65.3% in 1961–1970 to 69.3% in 1994–2003. We calculated the share for each station and year before averaging. The average amount of water from snowfall fell from 174 to 142 mm, while rainfall averaged about 334 mm in both periods. [Rain and snow breakdown](climate/results/indicators.csv) · [Snow season dates](climate/rain/snow_season.csv)

## Are unusual temperatures becoming more common?

Nine years in 1991–2020 exceeded the temperature threshold for Alberta’s warmest 10% of years in 1961–1990, compared with three in the earlier period. Two years in each period were both unusually warm and unusually dry. [Definitions](docs/diagnostics.md) · [Counts](climate/results/unusual.csv)

![Eight station records show fewer very cold days and little long-term change in the frequency of days reaching 30 °C.](climate/figures/extremes.png)

**Figure 8. On average, eight Alberta stations recorded fewer days with lows below −20 °C over 1949–2020.** The upper line counts days per year with highs of at least 30 °C. The lower line counts days with lows below −20 °C. Each station has equal weight. The dashed lines average ten years ending in the year shown. The two panels use different scales. [Annual station averages](climate/results/annual.csv) · [Station records](climate/temp/annual.csv)

At the eight stations, days below −20 °C fell from 47 to 32 per year on average between 1949–1958 and 2011–2020, while days reaching 30 °C averaged 3.4 and 3.6 respectively. The federal series includes estimates for missing days. We excluded years when any site had more than 36 estimated days as a check. The 60 remaining years from 1949 to 2014 still show a decline in very cold days. [Station selection and limitations](climate/temp/README.md)

## How much of Alberta experienced drought in 2023?

![Mapped drought coverage rose sharply after 2020 and reached its highest annual average in 2023.](climate/figures/drought.png)

**Figure 9. In 2023, an average of 56% of Alberta’s area appeared in moderate or worse drought on month-end maps.** Each bar averages the 12 month-end percentages for one year from 2003 to 2025. It does not measure how long a particular location stayed dry. Unclassified areas remain in the denominator, so a low share can also reflect missing coverage. [Annual drought coverage](climate/drought/annual.csv) · [Monthly maps and classification](climate/drought/monthly.csv)

## Is drought becoming more widespread in Alberta?

Alberta’s estimated drought trend depends on the end date, declining from 2003 to 2020 but rising from 2003 to 2025. June 2005 had no classified area in Alberta. The short record and changing coverage leave the long-term direction uncertain. [Drought methods](climate/drought/methods.md) · [Precipitation shortages over 12 months](climate/results/spi12.csv)

## What happened in Edmonton in 2026?

From January 1 through December 13, Edmonton International Airport recorded **457.3 mm of rain in 2026, up from 318.0 mm in 2025**. That was 139.3 mm more rain, an increase of 43.8%. Both years had readings for all 347 days.

| Airport measurement from January 1 to December 13 | 2025 | 2026 |
| --- | ---: | ---: |
| Days with at least 1 mm of rain | 52 | 50 |
| Days with at least 20 mm of rain | 2 | 8 |
| Most rain in one day | 32.9 mm | 45.9 mm |
| Total new snowfall | 89.6 cm | 81.4 cm |

The airport had two fewer rainy days by the 1 mm threshold, yet four times as many days reached 20 mm. The 2025 count was only two. A comparison of two partial years at one airport cannot tell us whether heavy rain is becoming more common across Alberta. [Check the airport observations](report/airport.csv)

From January 1 through December 13, 2026, Edmonton-area temperatures averaged 1.08 °C above their 2000–2024 average across 1,130 daily readings matched by station and calendar date. For the 1,063 pairs of readings from the same station and calendar day in both years, 2026 averaged 0.04 °C cooler than 2025. [Read the full Edmonton report](Edmonton.md) · [Compare the same dates](report/same_dates.csv)

## How reliable are these findings?

Only the long-term rise in Alberta’s average temperature passed the statistical test that accounted for all six main climate indicators. Testing the six questions together reduces the chance of mistaking a random fluctuation for a trend. The other five estimates remain uncertain. The ranges below are approximate 95% intervals for individual estimates. They describe uncertainty from variation between years. They cannot account for every gap or measurement error.

| Measurement | Period | Estimated change per decade | Approximate 95% interval |
| --- | --- | ---: | ---: |
| Alberta’s average temperature | 1948–2024 | +0.31 °C | +0.23 to +0.39 °C |
| Alberta’s total precipitation | 1949–2023 | −0.52 mm | −5.00 to +3.64 mm |
| Annual rain at five stations | 1961–2003 | −2.22 mm | −15.99 to +11.83 mm |
| Rain per day with at least 1 mm at five stations | 1961–2003 | −0.06 mm | −0.25 to +0.12 mm |
| Days with at least 20 mm of rain at five stations | 1961–2003 | −0.01 days | −0.23 to +0.19 days |
| Longest annual stretch below 1 mm of daily precipitation at five stations | 1961–2003 | +0.26 days | −0.77 to +1.38 days |

The provincial temperature series ends in 2024 because the newer download repeatedly failed. We used the complete earlier release throughout.

We cannot draw a single conclusion about all forms of severe weather because we lack comparable reporting histories for tornadoes, hail, freezing rain and blizzards.

- The [research protocol](research/protocol.md) sets out the questions and the rules for selecting records.
- The [research notes](research/review.md) explain how we measured uncertainty, checked the figures and tested alternative interpretations.
- The [source register](climate/sources.csv) identifies the federal observations and Alberta boundary files. The [Edmonton register](sources.csv) covers the separate local update.
- The [reproduction guide](research/reproduce.md) explains how to rebuild the tables and charts and review later revisions.
