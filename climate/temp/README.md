# Daily temperatures at eight Alberta locations

Environment and Climate Change Canada's [CanHomT V4](https://open.canada.ca/data/en/dataset/542b90f7-ab39-452c-be5c-2afebdc4724c) adjusts station temperatures to improve long-term comparability. These are station series. They cannot estimate an area-weighted Alberta mean, the effect of urban growth or conditions at every address in each community.

[Annual and seasonal indicators](annual.csv) cover eight selected series. The station codes in [ECCC's inventory](stations.csv) identify the series. The inventory's monthly starting dates can precede the daily records.

| Climate ID | Station |
| --- | --- |
| 3012220 | Edmonton South Campus |
| 3031094 | Calgary International CS |
| 3050519 | Banff CS |
| 3062696 | Fort McMurray CS |
| 3072921 | Grande Prairie A |
| 3025484 | Red Deer Regional A |
| 3017282 | Wetaskiwin AGCM |
| 3016124 | Stettler AGDM |

This sample covers major centres, two smaller central Alberta communities and a mountain station. All eight have complete daily series for 1949–2020 after ECCC's infilling, and no minimum exceeds the maximum. We set aside candidate series with such inversions, including Lethbridge (3033875), Medicine Hat (3034485) and Jasper (3053536). We did not change their readings. Differences in elevation, geography and missing observations matter when comparing locations. We have no historical land-use classification at the stations.

## How to interpret the table

- Each station has one row per year from 1949 through 2024. Every date must occur once. A valid day requires all three temperatures. Annual indicators are blank if any day is invalid. A season can still be complete when its year has a gap. Only three stations have complete annual data in 2021, one in 2022, one in 2023 and three in 2024. Keep 1949–2020 as the balanced comparison.
- ECCC estimates some missing temperatures from nearby conditions using ANUSPLIN. The table counts days marked I for any temperature under `infilled_days`. Edmonton South Campus includes 1,151 such days from 1949 to 2020, including a whole year. Smoothing can alter estimated extremes. Check whether results change when omitting years with substantial infilling. The [source documentation](README_CanHomTV4_mlydly_En.docx) explains the flags.
- All temperatures and differences are in degrees Celsius. The three annual means average the daily mean, high and low respectively. Each day receives equal weight. The anomaly subtracts the station's 1961–1990 average of annual means. Winter includes the preceding December and the current January and February. The first winter starts in December 1949 and appears under 1950. Other seasons run March–May, June–August and September–November.
- Hot days reach at least 30 or 35 °C. Cold days have a low below −20 or −30 °C. Freezing days have a high below zero. Warm nights have a low of at least 20 °C. Freeze-thaw days cross from strictly below to strictly above zero in the daily extremes. These columns count days. Heat and cold runs measure the longest consecutive stretches meeting the 30 °C high and below −20 °C low thresholds within the year.
- Frost-free days count the days strictly between the last minimum at or below zero in January–June and the first such minimum in July–December. If either frost is missing the interval is undefined.
- Change columns count absolute differences in daily means greater than 10 or 15 °C on adjacent dates. The 48-hour indicator takes the largest absolute difference between means two calendar days apart. Neither includes comparisons across year boundaries. These measurements cannot identify the largest change between individual hourly observations. Range averages daily high minus low. Variability averages the 12 monthly sample standard deviations of daily means.

## Reproduce the calculations

From this directory run `python -B build.py` to compare regenerated results with the saved CSV. Run `python -B test_station.py` for independent checks. The [source manifest](sources.json) records the release, official URLs and hashes. The local archive contains the original bytes of eight CSV members from the much larger national download. The upstream file hash and individual member hashes apply at different stages.

Run `python -B build.py --fetch /tmp/check-temperature` to reacquire and verify all three upstream files in a separate directory. Downloading the national archive requires about 145 MiB. A new upstream file fails verification until its changes are reviewed. The optional `--write` flag writes a replacement annual table in the selected directory.
