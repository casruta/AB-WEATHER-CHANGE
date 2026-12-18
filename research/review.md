# Alberta climate evidence review

We reviewed six primary outcomes and seven figures for the December 14, 2026 release. The [protocol](protocol.md) fixes the samples and outcomes. The [source index](../climate/sources.csv) links the ECCC products, Alberta boundary and Agriculture and Agri-Food Canada maps. The Edmonton update uses a [separate source register](../sources.csv).

## Findings and uncertainty

The [primary table](../climate/results/primary.csv) retains individual estimates, first and last decade means, annual direction counts, resampling results and adjusted probabilities. Each year gets equal weight. The slope is the fitted change per decade, using all annual values. It differs from subtracting two unusually warm or wet years. Station outcomes average the same sites each year. The five rain sites cannot represent northern Alberta.

For the six two-sided tests we used a 5% family error rate and Holm adjustment. We fit a straight line and resampled its residuals in four-year blocks with wraparound, 1,999 times with seed 2026. The 95% limits subtract the upper and lower error quantiles from the estimated rate. These individual intervals are approximate. This assumes short-lived dependence and roughly stable residual variation. First-lag residual correlations range from −0.19 to 0.16. The ratio of late to early residual standard deviations ranges from 0.92 to 1.35. Tests with two-year and eight-year blocks give the same interval directions. Irregular extremes, longer persistence, changing coverage and model choice may increase uncertainty. Treat the counts as averages across sites. We did not estimate return periods or the probability of a future event.

- **Temperature is robust over the observed record.** The raw probability is 0.0005, the smallest distinguishable in this run. The adjusted probability is 0.003. The median of all pairwise slopes gives 0.28 °C per decade. Omitting one year at a time gives 0.29 to 0.32 °C. Omitting a latitude band gives 0.28 to 0.32 °C. A more detailed provincial boundary changes the fitted slope by less than 0.001 °C per decade. The automated flag for sensitivity review is resolved here.
- **The other five trends are inconclusive.** All five intervals include zero. For total precipitation, even the sign changes when a single year is omitted in some runs. Station 3081680 alone covers 1954–2019. Its rainfall intensity slope is positive, whereas the five-site slope is negative. Neither sample establishes a recent province-wide change. [Compare sample and period choices](../climate/results/sensitivity.csv).
- **Drought coverage depends on the end year.** A line fitted through 2020 gives −8.11 percentage points per decade. Extending it to 2025 gives +7.42. Incomplete mapping and the influence of recent years rule out a firm trend claim. The largest monthly extent was about 93% in February 2024. An independent polygon calculation gave 92.55%, within 0.01 percentage points of the raster calculation.
- **Seasonal, station and model comparisons are exploratory.** The quadratic acceleration estimate has an interval spanning zero. After adjustment for a linear time trend, annual temperature and precipitation were negatively associated. [Model assumptions](../docs/diagnostics.md) and [lag choices](../climate/results/models.csv) explain the limits. No tested model supports a claim about the cause of a specific event.

In the [annual table](../climate/results/annual.csv), temp_anomaly_c and precip_mm describe Alberta. station_precip_mm describes the five rainfall sites. Temperature differences use 1961–1990 unless the heading identifies an alternative. Changing a fixed reference shifts the level and preserves the fitted slope. The [indicator table](../climate/results/indicators.csv) includes each season, station, region and geographic sample. In the sensitivity table, first10 and last10 use the first and last ten eligible observations even when years are missing.

## Independent checks and reader review

Separate agents reproduced all 924 monthly provincial temperature values and 901 precipitation values from the national archives. Independent checks matched the 215 rainfall station years, eight temperature members, 276 map hashes and six primary estimates. A separate calculation verified the intervals and adjusted probabilities. We caught a duplicate field name during development, separated station precipitation from the province and added a regression test. The [notebook](../climate.ipynb) provides a shorter independent calculation.

Two fresh reader agents interpreted the figures and captions before seeing the surrounding report. We checked the charts at mobile width and the second reader reviewed images up to 700 by 450 pixels. These checks assess how agents interpreted the report. They are not a survey of Albertans.

1. The reader distinguished 2024 being 1.69 °C above the reference from being 1.30 °C cooler than 2023. The provincial annual rows corroborate both readings.
2. The reader compared 0.61 °C per decade in winter with 0.22 °C in summer. We clarified the seasonal dates and uncertainty in the precipitation bars.
3. The reader interpreted the precipitation interval as allowing either direction. The primary table confirms the interval spans zero.
4. The reader identified warming across Alberta and mixed precipitation patterns. We named the latitude bands and clarified that colour alone cannot establish local significance.
5. The reader distinguished total rain from the average on days reaching 1 mm. The 2003 station average was 301.8 mm and the qualifying-day mean was 6.25 mm. We added rainy-day frequency and explained why averaging each station-year’s share differs from dividing pooled totals.
6. The reader distinguished the hot and cold thresholds and the two scales. The first and last decades averaged 47.1 and 32.1 very cold days per site. We clarified the years retained by the check on estimated temperatures.
7. The reader interpreted 56% as the 2023 mean of month-end mapped shares. The monthly record supports that interpretation and leaves location-specific duration unresolved.

Both readers recognized long-term warming and the limits of the rainfall evidence. The final reader also distinguished the two-year airport comparison from the provincial trend. The [previous local review](../report/reading.md) covers the preserved [Edmonton report](../Edmonton.md).

## Temperature comparisons between adjacent periods

The calendar and seasonal tables use the same adjusted station and gridded data as the main study. An independent calculation from monthly provincial records and eight station series confirmed the comparisons. We checked the draft Markdown with a fresh reader before sharing the calculations.

- The reader distinguished the 1990s station decrease of 0.17 °C from the provincial increase of 0.05 °C. The station mean was 2.89 °C.
- The reader identified a winter decrease of 0.42 °C and a summer increase of 0.47 °C between the 2000s and 2010s. December belongs to the next winter.
- The reader correctly interpreted the latest 0.42 °C rise and the overlap between moving comparisons. The final summary table replaces the draft chart. We checked the extreme and latest rows against the 58 differences. The table layout has not had a separate visual review.

These are exploratory comparisons. The choice of years affects the size and direction of the differences. The primary tests are unchanged.

## Earlier review for Figures 2 and 3 (superseded)

We used Python, pandas and Matplotlib to prepare four chart inputs and two static dashboards. We checked the annual line and signed bars, the calendar comparisons, all 58 moving comparisons and the seasonal grid against the reviewed series. The second dashboard supplements the earlier summary table. These are descriptive comparisons.

A reader saw the captions and both 370-pixel images in isolation. The reader distinguished area estimates from station means and correctly described the shared years in adjacent comparisons. Independent verification confirmed the numbers, including all 24 seasonal differences. The first reader found the source lines hard to read. We shortened and enlarged them. A fresh reader identified both ECCC sources at the same width and reported the following comparisons.

- Alberta averaged 1.30 °C cooler in 2024 than in 2023.
- The 1980s averaged 0.84 °C warmer than the 1970s.

The small axis labels require more effort to read on a phone. The full images and exact values are available through the README.

## Earlier layout review (superseded)

The revised images keep the cream paper, navy and rust accents, Inter labels and JetBrains Mono metadata. The first panel now shows the comparison used in the cards. The moving comparisons precede the calendar comparisons. The source values and periods are unchanged.

A fresh reader saw the captions and both images at 375 pixels wide. They correctly distinguished the eight-station series from the Alberta changes and the 43 warmer rolling periods from the six warmer calendar comparisons. An independent check confirmed the values. The reader flagged the two early station means below zero. Both are negative in the source, so we extended the labelled axis to −2 °C and checked the image again. Use the linked annual values for individual years that are hard to pick out at phone width.

## Velocity White Papers figures

A fresh reader checked both figures at 375 pixels wide. They read the 2020 endpoint as the average for 2011–2020 and identified the limited station coverage. The dashed line averages the current year and nine earlier years at the eight stations.

The 1980s averaged 0.84 °C warmer than the 1970s. The reader distinguished the six calendar comparisons from the 58 overlapping comparisons and identified the last two periods. We clarified the province-wide coverage in the caption. The source notes are small on phones. The README links to full-size charts and exact values.

After the label spacing change, a reader correctly identified all six signed changes at 375 pixels wide. A verifier matched them to the provincial CSV and checked that gridlines cleared the labels at 375 and 850 pixels. The moving bars show direction at phone width. See the linked table for exact values.

## Aligned decade values

A reader checked the 375 px export with the six values under the decades. They read the 1980s increase as +0.84 °C and identified the 1950s as the first comparison period. We named both periods for the first and last bars in the caption. The moving series has a linked table for exact values. A separate check reproduced the annual and decade comparisons from the grid and station data.

Edmonton snowfall and temperature values now share a right-hand column. The label checks passed with the publication fonts and the fallback fonts. We inspected the aligned rows at 375 pixels wide.

## First sentences of the provincial report

An independent reviewer who knew the earlier report read only the [numbered openings](../review/openings.txt) of this revision. The first reading was:

> Alberta warmed by an estimated 0.31 °C per decade from 1948 to 2024, with an approximate 95% interval of 0.23–0.39 °C per decade. Winter warmed faster than summer. Total precipitation had no clear provincial trend from 1949 to 2023. Five older station records cannot establish a recent province-wide rainfall trend, and the estimated drought trend changed direction when the end year changed. Warming was the only finding to pass the joint statistical check.

The reviewer flagged three risks. Line 56 now identifies overlapping comparisons of consecutive ten-year periods. Line 148 names the 2026 observation window. Line 152 distinguishes the six main climate indicators from the six calendar-decade comparisons. The reviewer confirmed that the revisions resolved all three concerns and gave this reading:

> Alberta warmed by an estimated 0.31 °C per decade from 1948 to 2024, with winter warming faster than summer. Temperatures rose in 43 of 58 overlapping comparisons of consecutive ten-year periods. Provincial precipitation showed no clear trend from 1949 to 2023. The five rainfall stations cannot establish a recent provincial trend, and the drought trend depends on the end year. Only the rise in average temperature passed the statistical check across six main climate indicators.

The [primary results](../climate/results/primary.csv) support the two provincial estimates and the restriction to five rainfall stations. The [protocol](protocol.md) defines the six tests. The [decade](../climate/results/temperature_decades.csv) and [moving](../climate/results/temperature_rolling.csv) tables confirm the fixed range and the 43 increases and 15 decreases. The [local data](../report/periods.csv) confirm the 2026 window. The revised captions describe the same nine figures and the data links are unchanged.

## Data report review

The revised methods explain the trend per decade and the adjustment for six tests. The estimated temperature increase was 0.31 °C per decade. Annual precipitation showed no clear trend. The review checked the opening sentences, section order and explanation of the calculations against the reported results.

## Attribution review, 17 December 2026

An independent AI reader first read the [opening sentences](../review/openings.txt) and reported the following.

> Alberta warmed by an estimated 0.31 °C per decade from 1948 to 2024, fastest in winter, while annual precipitation had no clear long-term trend, drought estimates depended on the end date and local station results had narrower coverage.

The reader confirmed this interpretation in context. An independent AI verifier checked the revised wording against the [source register](../climate/sources.csv) and the records below.

- Lines 23 and 25 identify Environment and Climate Change Canada as the publisher of [station records](../climate/temp/README.md) and [climate grids](../climate/grid/README.md). The Government of Alberta supplied the provincial boundary. The author selected grid cells and calculated averages. The eight temperature locations differ from the [five rainfall stations](../climate/rain/README.md).
- Line 33 identifies Agriculture and Agri-Food Canada as the publisher of the [Canadian Drought Monitor maps](../climate/drought/methods.md). The author calculated the annual average of 12 month-end shares.
- Line 119 identifies the adjustment for time. I checked the [association](../climate/results/models.csv) by fitting annual precipitation to year and temperature with an intercept for the 75 complete years. The result rounds to 12 mm less precipitation per 1 °C of additional warmth. It cannot establish causation. The reader confirmed that the active wording preserves this distinction.
- Line 147 distinguishes Environment and Climate Change Canada’s estimates of missing temperatures from the author’s check excluding years with more than 36 estimated days at any site.

The English report grew from 2,551 to 2,616 whitespace-separated words including Markdown. The French text clarifies the Holm correction and the averaging of rain shares. The French wording also identifies the June 2005 map as the source of a gap in [drought classification](../climate/drought/monthly.csv). Both editions passed the attribution scan. The existing Python checks reproduced the climate results from retained data and matched the Edmonton tables to the archived station exports. Numerical values, methodology, charts and link destinations are unchanged.

## Review of terminology and meaning in both languages

An independent AI reader read the openings first and then checked the complete English and French drafts. The reader understood the comparison as follows.

> Alberta warmed by an estimated 0.31 °C per decade from 1948 to 2024. Precipitation showed no clear long-term trend, and the drought trend depended on the end date.

A separate AI verifier checked the wording against the retained records. The 2023 drought maps give a mean monthly share of 55.77% for moderate or worse drought. The five rainfall stations provide no observations north of 55° N. The eight temperature stations track daily lows below −20 °C separately from daily highs of at least 30 °C.
