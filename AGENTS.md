# Working in this repository

Adapted from the [Alberta population and education spending agent guide](https://github.com/casruta/AB-Population-Increase-vs-Education-Spending/blob/8938356af1cbddce9f2d8a8dafb0aeb76d78d3e4/AGENTS.md).

## Data accuracy

- Use official Government of Canada or Government of Alberta datasets. Use Environment and Climate Change Canada's historical daily station exports for this repository's observed weather series.
- Record the station ID and climate ID, source URL, retrieval date, observation window, units, quality flags, and coverage. Retain the original exports with their checksums. Verify published numbers against the exports and record the calculation for derived figures.
- Distinguish measured snowfall (cm), snow on ground (cm), and liquid-equivalent total precipitation (mm). Preserve missing values, measured zeros, and source flags. A trace coded as zero by the source remains flagged in the original export. Publish an accumulation total only when the full stated window has daily observations.
- Keep the Edmonton-area station network and the 2000–2024 baseline for the existing comparisons. Match station, measurement, and calendar dates. Report coverage and identify any partial months or years.

## Scope and verification

- Start with the [2026 refresh plan](docs/2026-refresh-plan.md) for the source, scope, and reproduction workflow.
- Make the smallest change that reaches the affected CSVs, calculations, charts, and README. Reuse the existing data format and analysis script. Use the standard library and installed dependencies for the refresh.
- For changes to the data or calculations, run `python -m unittest discover -v`. Reproduce the published tables from the retained station exports and compare them with the clean CSV and the README evidence.
- For changes to the analysis, run `MPLBACKEND=Agg python "Data Analysis/data_analysis.py" --output-dir /tmp/edmonton-weather-plots` and inspect the affected figures for correct units, dates, and coverage.
- Follow the [government-data analysis harness](docs/data-analysis-harness.md) for presentation choices. Reuse the existing formats for data refreshes. For a new format or material redesign, agree on the audience and format first.
- Diagnose failed checks and make focused corrections supported by the evidence. If a source conflict or coverage gap affects a claim, record it and withhold the affected claim. After fixing a failing check, run the applicable validation again.
- Cite the official sources in the change summary and disclose remaining gaps. Before merging, have a reviewer confirm changed source values or methods against the original ECCC exports.

## Applying the report checks

Use the [pinned harness](https://github.com/casruta/DATA-HARNESS/tree/5941b334e08571747b5de70d1709d335ba4a6e26) in docs. Follow its [source rules](docs/PUBLIC_RECORDS.md), [tool selection](docs/TOOL_SELECTION.md), [writing standard](docs/PLAIN_LANGUAGE.md) and [reader review workflow](docs/AGENT_WORKFLOW.md). Keep the README as the public report for general readers. Lead each paragraph with its point and record an independent review of the first sentences before release. Use the existing monthly comparisons, signed temperature bars and snowfall columns. Report Celsius differences in degrees. Never divide Celsius temperatures to report growth. Compare snowfall only over matching complete periods at the same station. Recheck all evidence before renewing review hashes.

## Alberta climate study

Keep the local update intact alongside the provincial study. Follow the [research protocol](research/protocol.md) for temperature, precipitation, drought and extreme weather comparisons. Use the [time series checks](docs/ROBUSTNESS.md#review-annual-trends-and-changing-samples) to challenge direction, uncertainty, sample and source changes. Prefer verified federal series and provincial boundaries. Retain the original files or a reproducible extraction with source hashes for large archives. Restrict claims to the actual station sample or area. Rebuild all affected tables and figures before independent publication review.

## README temperature visuals

Follow the [cleaning priorities and input definitions](Clean%20Data/Temperature/README.md). Generate clean datasets separately from source archives. Use Python to build Velocity White Papers figures in figures.py with the harness palette, visible comparison periods, signed changes and accessible tables. Keep annual station temperatures separate from provincial changes. Rebuild and verify the inputs and figures together before publication.

Follow the [data report standard](docs/PLAIN_LANGUAGE.md#data-report-structure) for the research README. Preserve its length and explain calculations under Statistical methods. Run `python -B docs/tools/check_structure.py README.md` before publishing.
