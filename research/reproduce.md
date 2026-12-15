# How to reproduce or refresh the Alberta report

Use Python 3.12 from the root of the repository. The [research protocol](protocol.md) defines the primary measurements. Run the following commands to verify a checkout. The analysis runs offline after package installation.

```bash
python -m pip install -r requirements.txt
python -B -m unittest discover -v
python -B docs/tools/check_release.py
python -B check_climate.py
python -B weather_report.py
```

The first test suite includes checks on the published estimates. The harness tests the reusable calculations and review rules. The climate checker validates the register and the grid aggregation. It replays the station records and month-end drought coverage tables, runs the additional station and drought tests, recomputes all eleven result tables and renders nine charts in a temporary directory. The last command verifies the approved text, figures, sources and local comparisons against review.json. The [workflow](../.github/workflows/weather.yml) also regenerates the earlier Edmonton tables from original archives and compares them byte for byte.

## How to verify the original files

The [grid](../climate/grid/README.md), [rain and snow](../climate/rain/README.md), [station temperatures](../climate/temp/README.md) and [drought](../climate/drought/methods.md) guides document the source files and full extraction commands. For the separate 2026 update use the [Edmonton instructions](../docs/methods.md). Regional aggregation relies on official boundary geometry and cell areas. The online grid and drought replays require additional packages. The regular checks use the retained compact tables, station archives and original file hashes. They do not download several gigabytes on each run.

The [temperature inputs](../Clean%20Data/Temperature/README.md) feed the two Velocity figures. Refresh these four CSVs after the analysis. The image builder checks them against the results before plotting.

The [notebook](../climate.ipynb) demonstrates the calculations from the repository root. It uses pandas for tabular data and checks the estimates using a separate calculation. The standard analysis uses NumPy and SciPy for regression, rank estimates and distribution fitting. Matplotlib uses the harness style. Set WEATHER_FONT_DIR to the directory containing Inter and JetBrains Mono TTF files for the published typography. Without them the fallback fonts may change layout. The workflow verifies image inventory and reviewed hashes. Visual review is still needed when rendering changes.

## How to prepare a new release

1. Keep a clean checkout of the previous release. Download new files to a different location. Verify source versions, station identities, calendar coverage, cell boundaries and missing values before updating any inputs. Record unavailable sources and changes to the protocol. Never join different releases solely to extend the final year.
2. Repeat the extractions and audits in a candidate checkout. Review the fixed periods, protected site lists, thresholds and definitions in scripts and tests. Extend these explicitly when comparable complete years become available. The precipitation series currently spans 1949–2023 and the eight-station temperature sample ends in 2020.
3. Run the commands below from the candidate checkout. The first commands write candidate files. The comparison requires a previous checkout containing the provincial climate register.
4. Inspect added and lost observations, changed flags and revised units in each source. The comparison reports field changes across the climate CSVs and identifies sign, interval and scope changes for primary and secondary model estimates. It operates at the precision stored in the CSVs. Review upstream revisions even if a rounded value stayed unchanged.
5. Recheck each headline against its source and recalculate the notebook. Inspect the graphics at full size and phone width. Repeat the [reader procedure](../docs/AGENT_WORKFLOW.md) and document decisions before updating hashes, approved caption text and readings in review.json. Run the full verification suite on the candidate. Publish only the reviewed version.

```bash
python -B climate_sources.py --write
python -B climate_analysis.py
python -B temperature_inputs.py
python -B diagnostics.py
MPLBACKEND=Agg python -B figures.py
MPLBACKEND=Agg python -B local_charts.py
python -B climate_refresh.py ../previous-release --out ../climate-changes.json
```
