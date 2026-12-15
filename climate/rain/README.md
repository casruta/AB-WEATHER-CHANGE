# How much rain fell at five Alberta stations?

The [annual table](annual.csv) compares the same five stations from 1961 through 2003. The sample represents these locations. Two sites are near Edmonton, and none extends north of 55° N. Uneven coverage prevents a provincial estimate from these stations alone.

## Why does the comparison stop in 2003?

We screened the 435 Alberta files with climate identifiers beginning with 3 in [Environment and Climate Change Canada’s adjusted daily rainfall and snowfall dataset](https://open.canada.ca/data/en/dataset/d8616c52-a812-44ad-8754-7bcc0d8de305). We checked calendar years from 1949 through 2019. The Alberta inventory ends in May 2020. Each retained year must include all dates with nonnegative adjusted rain, adjusted snow water equivalent and quality-controlled total precipitation. Missing codes make a year ineligible.

We required at least five stations to avoid drawing the historical comparison from a single site. We chose the longest consecutive period meeting that condition before inspecting trends, favouring the latest end year in a tie. The [coverage register](coverage.csv) lists every eligible year by station. Requiring eight sites instead gives 1967–2003. Requiring ten gives 1965–1994. The [extended table](extended.csv) includes other complete years at the same five sites. Average those sites together only over their common dates. Changes in the mix of sites can distort a trend.

## What do the columns measure?

The [monthly table](monthly.csv) and annual tables calculate each measure within its own period. A run or five-day interval cannot cross a period boundary. Recompute annual extremes from daily data rather than summing monthly extremes.

| Columns | Meaning |
| --- | --- |
| rain_mm, rain_days, intensity_mm | Total adjusted rain includes traces. A rainy day has at least 1 mm. Intensity averages only those days. A blank means no day qualified. |
| rain10, rain20, rain30, rain50 | These counts include days at or above the indicated millimetres of rain. One day may meet multiple thresholds. |
| rx1_mm, rx5_mm, top5_pct | These report the largest one-day and five-consecutive-day rainfall totals and the share of all rain falling on the five wettest individual days. The share is blank when no rain fell. |
| wet_p99_mm, above_p99 | We use each station’s 1961–1990 rainy days to calculate its 99th percentile by linear interpolation between ranked values. We count days strictly above that fixed threshold. |
| snow_water_mm, precip_mm | These measure the water equivalent of snowfall and the independently quality-controlled total precipitation in millimetres. Snow depth cannot be inferred from these fields. |
| rain_pct, qc_delta_mm | Rain share divides adjusted rain by adjusted rain plus snow water equivalent. The denominator is undefined as a basis for shares at zero. The delta subtracts the component sum from the separately corrected total. We retain both because ECCC applies additional quality checks to the combined series. |
| dry_days, dry14, dry21, dry30 | The first field is the longest run of days with less than 1 mm of total precipitation per day. The others count distinct runs of at least 14, 21 and 30 days. Dry spells are one indicator of moisture conditions. They cannot independently establish a drought. |

The [snow season table](snow_season.csv) uses July through June, labelled by the June year. The first and last dates each require at least 1 mm of adjusted snowfall water equivalent. The inclusive span may contain many snow-free days. The count of qualifying days is shown separately. Snow cover requires another dataset.

## How can the tables be reproduced?

The [manifest](manifest.json) records station coordinates from the federal inventory, file hashes and retrieval URLs. The [subset archive](raw.zip) preserves the five source files with original flags. In the federal field guide, fields 11, 17 and 21 correspond to adjusted rain, adjusted snow water equivalent and the final quality-controlled total. The source uses −999.990 for missing measurements. Adjustments include trace corrections. These measurements may differ from unadjusted daily station reports.

From this directory, run `python build.py --out /tmp/rain-check` to regenerate the four indicator tables offline. Add `--source /tmp/AdjDlyRS.zip` to download the pinned 247 MB federal ZIP if absent and reproduce the station selection and coverage register. The full run stops on a changed archive hash. Review revisions before accepting a new release.
