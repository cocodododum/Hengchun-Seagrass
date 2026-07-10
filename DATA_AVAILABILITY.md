# Data Availability statement (draft for the manuscript)

> Paste the paragraph below at the end of the manuscript, immediately before the
> References. Replace the two placeholders (Zenodo DOI and GitHub URL) once the
> repository is published and archived. Written in English for the international
> readership, following the open data/code archiving guidance of
> Huettmann & Arhonditsis (2023, *Ecological Informatics* **76**, 102132).

---

## Data availability

All data and code needed to reproduce the results of this study are openly and
permanently available. The processed datasets — seasonal and annual time series
of seagrass attributes for the five study sites (Wanliton, Dakwan, Nanwan, and
the two reef flats), the Pacific Meridional Mode (PMM) index, the CP-ENSO index,
and the local meteorological records (air temperature, rainfall, and seawater
salinity) — together with the complete analysis code (R and Python) are archived
in a permanent, citable Zenodo repository
(https://doi.org/10.5281/zenodo.18353346) and are also maintained on GitHub
(https://github.com/cocodododum/Hengchun-Seagrass). The repository
contains the time-series imputation pipeline, the lead–lag correlation,
mediation (bootstrap, 5,000 resamples), Granger causality, and leave-one-out
cross-validation (LOOCV) analyses, and the figure- and table-generation scripts,
each documented in a README that maps every file to the corresponding result,
table, or figure in the article. The raw monthly PMM index is available from the
NOAA Physical Sciences Laboratory
(https://psl.noaa.gov/data/timeseries/monthly/PMM/). Sea surface temperature and
outgoing longwave radiation fields used for the correlation and regression maps
(Figs 5 and 7) are the publicly available NOAA/NCEP reanalysis products cited in
the Methods. No access restrictions apply. Code is released under the MIT licence
and data under the Creative Commons Attribution 4.0 (CC BY 4.0) licence.

---

### Notes for finalising (delete before submission)
- **Keep the existing Zenodo DOI**: this repository is already linked to Zenodo via
  GitHub. Concept DOI (all versions) = `10.5281/zenodo.18353346`; first release
  v1.0.0 = `10.5281/zenodo.18353347`. To archive the updated code under the **same
  concept DOI**, just create a new GitHub **Release** (a new tag, e.g. `v1.1.0`);
  Zenodo automatically mints a new version DOI under the same concept DOI. Cite the
  **concept DOI** above — it always resolves to the latest version.
- The first release (v1.0.0, the DOI the manuscript currently links to) is nearly
  empty, so update the manuscript's Zenodo link to the **concept DOI**
  (https://doi.org/10.5281/zenodo.18353346) so readers reach the real code.
- The Fig 5 / Fig 7 climate-field maps were produced from external reanalysis
  data (NOAA/NCEP), not from files in this repository; the statement points
  readers to those public sources rather than re-hosting them.
- Keep the wording in English (journal requirement).
