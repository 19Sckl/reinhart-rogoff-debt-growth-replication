# Data dictionary and sample construction

## Historical RR/HAP panel

Primary file: `data/rr_keycolumns.csv` (1,275 rows; 20 advanced economies; 1946–2009). One row is one country-year in the PERI/HAP public key-columns extract.

| Column | Type / unit | Description |
|---|---|---|
| `country` | text | Country label from the public key-columns workbook |
| `year` | integer | Calendar year |
| `debt_gdp_pct` | numeric, percent of GDP | Public debt-to-GDP ratio; 125 means 125%, not 1.25 |
| `source_bucket` | text | Original category from the public workbook: `0-30%`, `30-60%`, `60-90%`, `Above 90%` |
| `gdp_growth_pct` | numeric, percent per year | Annual real GDP growth |

The scripts derive `debt_bucket` from the numeric ratio using right-closed bins: `debt <= 30`, `30 < debt <= 60`, `60 < debt <= 90`, and `debt > 90`. The numeric rule is tested against the published source bucket. Missing values remain blank / NA. There are 74 rows without a debt ratio and 37 without growth; 1,175 rows have both. Missing sets overlap, so counts must be calculated from the columns rather than subtracted mechanically.

## Wider World Bank WDI snapshot

Primary file: `data/wdi_snapshot_1970_2024.csv` (11,935 economy-year rows after excluding regional aggregates, 1970–2024). Source and retrieval metadata: `data/wdi_snapshot_1970_2024_metadata.json`.

| Column | Description |
|---|---|
| `iso3` | World Bank economy identifier (three characters) |
| `country` | World Bank economy label |
| `year` | Calendar year |
| `debt_gdp_pct` | WDI indicator `GC.DOD.TOTL.GD.ZS`, central-government debt, total (% of GDP) |
| `gdp_growth_pct` | WDI indicator `NY.GDP.MKTP.KD.ZG`, GDP growth (annual %) |
| `region` | World Bank region label used for geography audit |

The extension filters aggregate series using the World Bank country metadata's `region_id != NA`, then merges the debt and growth indicators on economy/year. 1,649 observations have both debt and growth values, across 109 economies. The WDI debt definition and coverage are not identical to RR's historical measure; report the source, retrieval date, transformations, and missingness.
