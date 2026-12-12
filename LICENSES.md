# Licenses, attribution, and reuse

This repository combines original analysis files with third-party data and code. **Do not assume one blanket license applies to every file.**

## Public HAP / PERI materials

The PERI publication page describes the HAP 2013 data and code archive as open-source under the **BSD 2-Clause License**. The original archive is preserved at `source/HAP_code_data_2013-05-17.zip`; its own README is at `source/HAP_readme_2013-05-17.txt`. Cite Thomas Herndon, Michael Ash, and Robert Pollin (2013/2014) and retain the upstream notices when redistributing.

Source: <https://peri.umass.edu/publication/does-high-public-debt-consistently-stifle-economic-growth-a-critique-of-reinhart-and-rogoff/>

## World Bank WDI snapshot

The newer-data extension uses World Bank World Development Indicators entries:

- `GC.DOD.TOTL.GD.ZS` — Central government debt, total (% of GDP).
- `NY.GDP.MKTP.KD.ZG` — GDP growth (annual %).

The snapshot is included at `data/wdi_snapshot_1970_2024.csv`; its retrieval date, API last-updated date, indicators, transformations, and caveats are recorded in `data/wdi_snapshot_1970_2024_metadata.json`. Attribute the World Bank and cite the indicators and retrieval date. Consult the current indicator metadata and World Bank reuse terms before downstream redistribution or commercial reuse; data are transformed by merging the indicators and deriving debt buckets.

## Original files created for this repository

The replication scripts, README, tests, and explanatory material were assembled for this project. No blanket license is asserted for those original additions here. **Before making this repository public, the repository owner should choose and add a license for their own contributions** (for example, MIT or BSD-2-Clause) and confirm that the chosen license is compatible with third-party notices. If undecided, keep the repository private until you are comfortable with the terms.

## Important scope boundary

The public HAP archive and its public key-columns dataset are supplied. This repository does not include the complete formula-filled RR working workbook as a separate original artifact. Do not add or redistribute materials you do not have permission to publish.
