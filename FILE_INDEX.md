# File index

This is the inventory of the GitHub-ready project folder. Paths are relative to the repository root.

## Repository and documentation

| Path | Purpose |
|---|---|
| `README.md` | Project overview, methods, results, quickstart, limitations |
| `GITHUB_PUBLISHING_GUIDE.md` | How to create, populate, and polish the GitHub repository |
| `DATA_DICTIONARY.md` | Variables, units, bucket edges, sample counts, WDI mapping |
| `CITATION.md` | Bibliographic citations and suggested data attribution |
| `LICENSES.md` | Mixed-source licensing and reuse notes |
| `docs/Reinhart_Rogoff_Replication_Guide.pdf` | Full step-by-step guide, historical data appendix, code listings, extension and interpretation notes |
| `requirements.txt` | Python packages needed to run the scripts and tests |
| `.gitignore` | Excludes local environments, caches, secrets, and temporary files |
| `.gitattributes` | Normalizes text line endings and marks binary artifacts |
| `.github/workflows/reproducibility.yml` | GitHub Actions workflow that reruns analyses and tests on pushes / pull requests |
| `tests/test_reproduction.py` | Checks expected rows, key counts, and headline means |

## Code

| Path | Purpose |
|---|---|
| `code/replicate_rr.py` | Historical HAP data validation, debt buckets, pooled/equal-country summaries, chart, and leave-one-country-out check |
| `code/modern_wdi_extension.py` | WDI API refresh or snapshot analysis, coverage, debt buckets, and illustrative fixed-effects associations |

## Data

| Path | Purpose |
|---|---|
| `data/rr_keycolumns.csv` | Standardized 1,275-row public historical country-year dataset |
| `data/RR-keycolumns_source.xlsx` | Source-format PERI/HAP key-columns workbook |
| `data/wdi_snapshot_1970_2024.csv` | Dated World Bank WDI economy-year snapshot with missing values retained |
| `data/wdi_snapshot_1970_2024_metadata.json` | WDI indicator codes, API endpoints, retrieval/update dates, and transformation notes |

## Source archive

| Path | Purpose |
|---|---|
| `source/HAP_code_data_2013-05-17.zip` | Complete public PERI/HAP data and code archive (includes source data and original HAP R files) |
| `source/HAP_readme_2013-05-17.txt` | Upstream documentation describing the archive's contents |

## Generated outputs

| Path | Purpose |
|---|---|
| `output/rr_cleaned_country_year.csv` | Historical rows plus the derived debt bucket |
| `output/rr_bucket_summary.csv` | Historical bucket means, medians, counts, country counts, and equal-country sensitivity |
| `output/rr_country_bucket_means.csv` | Growth means and number of years by country/bucket |
| `output/rr_leave_one_country_out.csv` | Leave-one-country-out historical bucket means |
| `output/rr_data_checks.csv` | Historical sample, missingness, duplicate, and bucket-validation checks |
| `output/rr_run_summary.json` | Machine-readable historical run summary |
| `output/rr_published_vs_recomputed.png` | Historical published-versus-recomputed comparison figure |
| `output/wdi_panel_input_used.csv` | WDI country-year rows used by the extension (snapshot values, missingness retained) |
| `output/wdi_bucket_summary.csv` | WDI bucket counts, economy counts, pooled means/medians, and equal-economy sensitivity |
| `output/wdi_coverage_by_year.csv` | Annual data availability checks |
| `output/wdi_twfe_associations.csv` | Country/year fixed-effects association estimates with country-clustered standard errors |
| `output/wdi_run_summary.json` | Machine-readable WDI run summary and source metadata |
| `output/wdi_debt_bucket_means.png` | WDI descriptive bucket figure |

Re-run `python code/replicate_rr.py` and `python code/modern_wdi_extension.py` to regenerate the outputs from the checked-in data snapshots.
