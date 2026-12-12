# Reinhart–Rogoff Debt & Growth Replication

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](#quickstart)
[![Reproducible](https://img.shields.io/badge/research-reproducible-176B70)](#reproduce-the-results)

A transparent, code-first replication of the postwar debt-to-GDP bucket analysis in Reinhart & Rogoff (2010), an audit of the Herndon–Ash–Pollin (HAP, 2013) critique, and a wider-sample extension using World Bank WDI data.

> **Headline result:** From the public HAP country-year rows, the pooled mean real GDP growth rate in the `>90%` debt/GDP bucket is **2.168%** (110 complete country-years), which rounds to HAP's **2.2%**. RR reported **−0.1%** for its published mean. This is a descriptive re-tabulation, not a causal estimate.

## Research question

Does average real GDP growth fall sharply when public debt exceeds 90% of GDP? RR grouped country-year observations into four bins and compared growth averages. HAP showed that the striking published mean was sensitive to a spreadsheet range error, postwar country-year inclusion choices, and the choice to weight country averages equally rather than pool country-years.

This repository focuses on the 20 advanced-economy postwar panel, 1946–2009. It does **not** claim to reproduce RR's separate long historical sample or emerging-market sample, and it does not claim that debt has no economic costs.

## Quickstart

Python 3.10+ is recommended. From the repository root:

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# Historical replication — fully offline
python code/replicate_rr.py

# Wider WDI extension — uses the included snapshot, also offline
python code/modern_wdi_extension.py

# Checks the stored outputs after the two scripts run
python -m unittest discover -s tests -v
```

To fetch a new WDI vintage (internet required; no API key):

```bash
python code/modern_wdi_extension.py --refresh --start 1970 --end 2024
```

The end year is explicit because debt availability is not the same as GDP-growth availability. Check the API's current coverage before changing the window.

## Repository layout

```text
.
├── .github/workflows/reproducibility.yml   # automated rerun/check on push and PR
├── code/                                   # analysis scripts
├── data/                                   # historical data + dated WDI snapshot
├── docs/                                   # full PDF replication guide
├── output/                                 # checked tables, figures, logs and input used
├── source/                                 # public HAP archive and its README
├── tests/                                  # lightweight result checks
├── .gitattributes
├── .gitignore
├── CITATION.md
├── DATA_DICTIONARY.md
├── FILE_INDEX.md
├── GITHUB_PUBLISHING_GUIDE.md
├── LICENSES.md
├── README.md
└── requirements.txt
```

See [`FILE_INDEX.md`](FILE_INDEX.md) for a file-by-file inventory, [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md) for variables and sample construction, and [`docs/Reinhart_Rogoff_Replication_Guide.pdf`](docs/Reinhart_Rogoff_Replication_Guide.pdf) for the full step-by-step walkthrough, historical data appendix, complete code listings, weighting discussion, WDI extension, and causal-inference cautions.

## Historical data and variables

`data/rr_keycolumns.csv` is a standardized copy of the five-column country-year dataset published in the PERI/HAP replication archive. It contains 1,275 rows for 20 countries; Italy's series starts in 1951. Missing values remain blank.

| Column | Meaning |
|---|---|
| `country` | Country name as supplied in the public key-columns file |
| `year` | Calendar year |
| `debt_gdp_pct` | Public debt/GDP, in percent (e.g., 125 means 125% of GDP) |
| `source_bucket` | Original source bucket label |
| `gdp_growth_pct` | Annual real GDP growth, in percent |

The script rebuilds bins from `debt_gdp_pct` and asserts agreement with the source labels. Edges are right-closed: `<=30`, `>30 to <=60`, `>60 to <=90`, and `>90`. A value of exactly 90 belongs in `60–90%`.

## Reproduce the results

Run:

```bash
python code/replicate_rr.py
```

The script validates that `(country, year)` is unique, keeps missing values missing, checks the source labels against numeric re-bucketing, then writes pooled means, medians, country means, and leave-one-country-out sensitivity outputs.

| Debt/GDP bucket | Complete country-years | Countries | Pooled mean growth | Median growth |
|---|---:|---:|---:|---:|
| 0–30% | 426 | 17 | 4.174% | 4.145% |
| 30–60% | 439 | 20 | 3.092% | 3.105% |
| 60–90% | 200 | 19 | 3.187% | 2.898% |
| >90% | 110 | 10 | 2.168% | 2.335% |

The table uses **pooled country-year weights**. `rr_bucket_summary.csv` also reports an **equal-country mean**: average growth within each country and bucket first, then average those country means with one equal vote per country. These answer different questions; the equal-country figure in this public-data re-tabulation is not a byte-for-byte reproduction of RR's exact sample choices.

## Outputs

The historical script writes:

- `output/rr_cleaned_country_year.csv` — raw fields plus the derived bucket.
- `output/rr_bucket_summary.csv` — means, medians, SDs, observation counts, and equal-country sensitivity.
- `output/rr_country_bucket_means.csv` — country-level means inside each bucket.
- `output/rr_leave_one_country_out.csv` — sensitivity to omitting one country at a time.
- `output/rr_data_checks.csv` and `output/rr_run_summary.json` — input validation and run metadata.
- `output/rr_published_vs_recomputed.png` — chart of RR's published means versus the pooled re-tabulation.

The WDI script writes `output/wdi_bucket_summary.csv`, `output/wdi_coverage_by_year.csv`, `output/wdi_panel_input_used.csv`, `output/wdi_twfe_associations.csv`, `output/wdi_run_summary.json`, and `output/wdi_debt_bucket_means.png`.

## Wider-data extension

The included WDI snapshot was retrieved on **2026-12-11**; the API metadata reported **2026-11-11** as its last update. It requests 1970–2024 and uses:

- `GC.DOD.TOTL.GD.ZS` — Central government debt, total (% of GDP).
- `NY.GDP.MKTP.KD.ZG` — GDP growth (annual %).

After filtering regional aggregates, the snapshot contains 11,935 economy-year rows across 217 economies. Only 1,649 rows have both debt and growth observed, spanning 109 economies. Missingness is substantial. WDI's central-government debt series is **not identical** to RR's historical series; do not present this as an apples-to-apples update.

The extension also fits illustrative country- and year-fixed-effects models with standard errors clustered by economy. The script labels these as associations. Fixed effects and lagged debt do not, by themselves, identify a causal effect.

## Interpretation and limitations

- A bucket table is a correlation/description, not a causal design.
- Weak growth can raise the debt/GDP ratio through a smaller GDP denominator, weaker tax revenues, and automatic stabilizers. Debt may also affect growth; both directions can operate.
- The HAP critique identifies a spreadsheet range error, disputed postwar country-year exclusions, and a consequential weighting choice. Reinhart & Rogoff acknowledged the coding error and defended equal-country weighting as a purposeful method. See the cited response and errata.
- Country-year observations are serially correlated. A panel with 20 countries does not provide 1,175 independent experiments.
- WDI definitions, country coverage, source years, and missingness differ from the historical dataset.
- The outputs reproduce the included data vintage; a refreshed API pull can revise historical figures.

## Citation and source notes

Please cite Reinhart & Rogoff (2010), Herndon, Ash & Pollin (2013/2014), PERI/HAP's public key-columns data, and the World Bank WDI indicators if you use this repository. Full citations and links are in [`CITATION.md`](CITATION.md). License and attribution notes for the mixed-provenance files are in [`LICENSES.md`](LICENSES.md).
