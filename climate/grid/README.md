# How we calculated climate averages for Alberta

The [monthly table](monthly.csv) reports how much warmer or cooler each month was than the average for the same month in 1961–1990. It also reports total precipitation in millimetres of water, including the water in snow. This measure cannot tell us how much fell as rain. Blank cells mean the source does not cover that period.

## What the grids measure

Environment and Climate Change Canada estimates conditions between observing stations on a grid with roughly 10 km spacing. The [temperature archive](https://crd-data-donnees-rdc.ec.gc.ca/CDAS/products/CanGridTV4/) contains monthly CanGridT V4 mean temperature departures from January 1948 through December 2024. The [precipitation archive](https://crd-data-donnees-rdc.ec.gc.ca/CDAS/products/CanGridP_V2/) contains CanGridP V2 monthly totals from December 1948 through December 2023. We used V4 for the entire temperature series because we could not obtain a complete V4.1 file. We did not append recent raw station readings. The [source manifest](sources.json) gives exact government URLs, versions, dates, sizes and SHA-256 hashes.

For each cell, we subtract the 1961–1990 mean departure for that calendar month from the published departure. This gives January and July their own local reference temperatures. The operation shifts the reference point and preserves the trend. We weight each cell by the grid area supplied with CanGridP after verifying that the two grids have identical coordinates.

We select cells whose centres lie inside the [Alberta provincial boundary](https://geospatial.alberta.ca/titan/rest/services/boundary/goa_administrative_area/MapServer/0). The primary polygon uses the province's 0.001° simplification option. The 7,021 whole cells approximate the province and can extend across its edges. Their combined area is the area represented in this calculation. Nearby estimates can draw on the same station observations. They cannot be counted as independent experiments.

The [regional weights](weights.csv) divide the grid into three bands. North starts at 56° N. Central starts at 53° N and ends below 56° N. South covers the remaining cells below 53° N. These boundaries describe this analysis only. They do not identify municipal limits or distinguish mountain terrain. The [sensitivity table](sensitivity.csv) also uses the full boundary at its original precision and tests equal weighting of all cells.

## Reading the results

The [annual](annual.csv) and [seasonal](seasonal.csv) tables average the monthly temperature differences with equal weight per month and sum the monthly precipitation. Winter 1949 includes December 1948, January 1949 and February 1949. Spring covers March through May, summer covers June through August and autumn covers September through November. We require complete periods. All years from 1949 to 2023 have both annual measures.

Each [map row](map.csv) represents a grid centre. Its slopes come from ordinary least squares regression of annual values against year, multiplied by ten. Temperature uses 1948–2024 and precipitation uses 1949–2023. These descriptive slopes do not test statistical significance at individual cells.

## Reproduce the tables

Run these commands from the repository root with the main analysis dependencies installed. The first command checks the tables offline. It tests regional weights, coverage, reference means, annual and seasonal calculations and the consistency of mapped and provincial slopes.

```bash
python climate/grid/verify.py
python -m pip install shapely==2.2.0 netCDF4==1.7.5.1.post1
python climate/grid/extract.py /tmp/alberta-climate-cache /tmp/alberta-grid
python climate/grid/audit.py /tmp/alberta-climate-cache
for path in climate/grid/*.csv; do cmp "$path" "/tmp/alberta-grid/${path##*/}"; done
```

The full extraction downloads about 3 GB once. Store the cache outside the repository. If a checksum changes, retain both releases separately and review the difference before updating the manifest. The extractor stops if a source changes, grid coordinates differ or a selected monthly reading is missing.

The second extraction reads the same files with SciPy, tests point inclusion with Matplotlib and applies the reference period after averaging across Alberta. It checks all provincial months to the precision shown. This checks the calculation using another method. Both methods still depend on the same source measurements.
