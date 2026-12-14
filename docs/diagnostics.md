# How we checked for changes in Alberta's weather

These secondary checks use annual and monthly averages across Alberta. A provincial average can hide severe conditions in individual communities. Precipitation includes the water equivalent of snow. The results cannot separate rain from snow.

Run `python diagnostics.py` from the repository root. It reads the Alberta rows in `climate/grid` and writes four files in `climate/results`. It checks for gaps and reconciles the December annual precipitation sums with the annual file within 0.01 mm. Annual tests use complete calendar years. Monthly precipitation begins in December 1948, so the first complete rolling window ends in November 1949. The first complete calendar year for precipitation is 1949. The association and unusual-year counts use the overlap.

## Has the rate of warming changed?

In `models.csv`, the acceleration estimate describes how much the fitted warming rate changes in a decade, in degrees Celsius per decade per decade. For example, an estimate of 0.05 would mean that the warming rate increases by 0.05 °C per decade every ten years. We fit annual temperature departures to an intercept, time in decades measured from the middle of the record, and half the square of that time. The coefficient on the final term estimates acceleration. This model assumes a smooth change in slope across the full period. It could miss abrupt shifts. If the interval includes zero, the data leave the direction of acceleration uncertain.

## Do warmer years tend to be wetter?

We fit annual precipitation in millimetres to an intercept, a linear time trend and the same year's temperature departure. The association estimate in `models.csv` gives the expected difference in annual precipitation for a 1 °C difference in temperature after accounting for that time trend. Other influences can affect both variables. The estimate cannot establish cause or predict changes at individual stations.

Both models use least squares. We estimate approximate 95% intervals using Newey–West standard errors with Bartlett weights and a sample correction of n / (n − k), where n counts years and k counts coefficients. We use a Student t reference with residual degrees of freedom. The primary lag is four years. Lags of one and eight years test sensitivity to the treatment of dependence across years. We apply Holm's adjustment to both two-sided p-values within each lag. We interpret only the primary pair as tests and report pointwise intervals. Long persistence, unusual endpoints and model misspecification can reduce accuracy. These secondary checks are exploratory.

## How often were years unusually warm, cold, wet or dry?

In `annual_flags.csv`, one indicates that a year met the definition and zero indicates that it did not. We calculate each measure's 10th and 90th percentiles from the 30 annual values in 1961–1990 using linear interpolation. Warm and wet years exceed the respective upper thresholds. Cold and dry years fall below the lower thresholds. A warm, dry year satisfies both definitions in the same calendar year. The heat and lack of precipitation may have occurred in different seasons or regions.

The file `unusual.csv` compares counts for 1961–1990 with 1991–2020. The reference period sets its own thresholds, so roughly three years in each tail are expected by construction. Counts are descriptive. A small difference in counts cannot by itself establish a long-term trend.

## How unusual were 12-month precipitation totals?

The Standardized Precipitation Index (SPI) expresses how unusual a precipitation total was for the time of year. Our [method follows the general approach described by Agriculture and Agri-Food Canada](https://agriculture.canada.ca/imagery-images/rest/services/agclimate/standardized_precipitation_index/ImageServer). We calculate our own provincial series. The official drought monitor also considers other evidence.

Each row in `spi12.csv` covers the named month and the preceding eleven months. For each ending month we fit a gamma distribution by maximum likelihood to the 30 positive totals ending in that month in 1961–1990, fixing location at zero. We transform each cumulative probability to a standard normal score. Negative values indicate precipitation below the fitted median. The December count in `unusual.csv` uses scores of −1 or below. That threshold differs from the 10th percentile used for the annual dry flag.

Neighbouring monthly windows share eleven months, so a run of low scores can describe the same deficit. Estimates in the tails depend on only 30 reference values per month and the assumed distribution. The index measures precipitation shortages and leaves out evaporation, soil moisture and water supply. It cannot measure the share of Alberta in drought.
