# How much of Alberta did the Canadian Drought Monitor classify as being in drought?

[Monthly estimates](monthly.csv) cover all 276 month ends in 2003–2025. November 2002 is the first available raster. The [annual table](annual.csv) gives each of 12 month-end maps equal weight. It also reports the largest monthly share, its first month of occurrence and the number of months when at least half of Alberta was mapped in drought. Annual means describe typical monthly extent. They cannot tell us how much distinct land experienced drought during the year or how long any one location stayed dry.

Agriculture and Agri-Food Canada (AAFC) produces the [Canadian Drought Monitor](https://open.canada.ca/data/en/dataset/292646cd-619f-4200-afb1-8b2c52f984a2). Its [classification guide](https://agriculture.canada.ca/atlas/data_donnees/canadianDroughtMonitor/supportdocument_documentdesupport/en/ISO_19131_Canadian_Drought_Monitor_Data_Product_Specification.pdf) distinguishes abnormally dry areas (D0) from moderate (D1), severe (D2), extreme (D3) and exceptional (D4) drought. The monthly columns are exclusive percentages. Annual D1+ combines D1 through D4. D2+ and D3+ are nested subsets.

We selected the centres of 5 km Web Mercator cells inside the [Government of Alberta boundary](https://geospatial.alberta.ca/titan/rest/services/boundary/goa_administrative_area/MapServer/0/query?where=1%3D1&outSR=4326&maxAllowableOffset=0.001&f=geojson). The denominator includes the whole province. We weighted cells by their area in the EPSG:6933 equal-area projection to account for changes in ground area with latitude. Grid placement and boundary pixels create small differences from exact polygon intersections. Figures describe mapped area and are not official AAFC percentages. Code 5 (other), unclassified cells and areas outside each raster remain in the denominator. The maps do not establish that every unmarked location was drought-free. The May and June 2013 rasters end inside the southern edge of the province. Changing map coverage and the short record limit long-term interpretation.

## Checks and source versions

All sources were retrieved December 14, 2026. Each monthly row identifies the file in the [AAFC directory](https://agriculture.canada.ca/atlas/data_donnees/canadianDroughtMonitor/data_donnees/tif/) and its SHA-256 checksum. The boundary URL and checksum are in [drought.py](drought.py). Run these commands from this folder.

```bash
python drought.py
python -m unittest test_drought
python drought.py --replay /tmp/cdm-cache
```

The first two commands work offline. The optional third command downloads all original maps, verifies their hashes and reproduces the percentages. It requires NumPy, Pillow, pyproj and Shapely 2. Changes to source versions require review.

For an independent check, we intersected the [February 2024 D1+ polygons](https://agriculture.canada.ca/atlas/data_donnees/canadianDroughtMonitor/data_donnees/geoJSON/areasofDrought/2024/cdm_2402_drought_areas/CDM_2402_D1_LR.geojson) with the provincial boundary in EPSG:6933 and divided the overlap area by Alberta's area. The polygon estimate was 92.551% and the raster estimate was 92.550%. The [December 2025 polygons](https://agriculture.canada.ca/atlas/data_donnees/canadianDroughtMonitor/data_donnees/geoJSON/areasofDrought/2025/cdm_2512_drought_areas_json.zip) yielded 34.345%, compared with 34.375% from the raster.

The two vector source SHA-256 checksums in chronological order are `63b2579598c03ab0fe930816f6d2f6ae358ce240bb46dcdcd5da14b945ddf1e4` and `cca4de51bdcd2a88c50b74bcb750b0cbb9ade9ed6cb622defa47b05dae94638d`.
