# Citation

If you use this repository, cite the original study, replication critique, and data sources that match the portion of the project you use.

## Core papers

1. Reinhart, Carmen M., and Kenneth S. Rogoff. 2010. “Growth in a Time of Debt.” *American Economic Review: Papers & Proceedings* 100(2): 573–578. https://doi.org/10.1257/aer.100.2.573. NBER Working Paper 15639: https://www.nber.org/papers/w15639.
2. Herndon, Thomas, Michael Ash, and Robert Pollin. 2014. “Does High Public Debt Consistently Stifle Economic Growth? A Critique of Reinhart and Rogoff.” *Cambridge Journal of Economics* 38(2): 257–279. https://doi.org/10.1093/cje/bet075. Earlier working paper: PERI Working Paper 322 (2013), https://peri.umass.edu/publication/does-high-public-debt-consistently-stifle-economic-growth-a-critique-of-reinhart-and-rogoff/.

## Historical replication data and code

Herndon, Thomas, Michael Ash, and Robert Pollin. 2013. Public data and code archive for the critique of Reinhart and Rogoff, updated 17 May 2013. PERI, University of Massachusetts Amherst. https://peri.umass.edu/images/WP322HAP-RR-GITD-code-2013-05-17.zip.

The standardized `data/rr_keycolumns.csv` is derived from the public `RR-keycolumns.xlsx` distributed in that archive. Cite PERI/HAP and state that the country-year rows were re-bucketed by debt/GDP and summarized by the supplied scripts.

## Wider-data extension

World Bank. *World Development Indicators*. Indicators `GC.DOD.TOTL.GD.ZS` and `NY.GDP.MKTP.KD.ZG`, retrieved 11 December 2026; API metadata last updated 11 November 2026. The snapshot is included in `data/wdi_snapshot_1970_2024.csv`; metadata and transformations are described in `data/wdi_snapshot_1970_2024_metadata.json`.

- Debt indicator: https://data.worldbank.org/indicator/GC.DOD.TOTL.GD.ZS
- Growth indicator: https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG
- Indicators API documentation: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392-about-the-indicators-api

## Suggested short attribution

> Historical debt/GDP and real-growth rows: PERI/HAP public key-columns dataset (Herndon, Ash & Pollin, 2013), re-bucketed and summarized in this repository. WDI extension: World Bank World Development Indicators, indicators GC.DOD.TOTL.GD.ZS and NY.GDP.MKTP.KD.ZG; snapshot retrieved 2026-12-11; merged by economy-year and bucketed by debt/GDP. See `LICENSES.md` for provenance and reuse notes.
