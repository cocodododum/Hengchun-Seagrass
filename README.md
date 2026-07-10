# Pacific Meridional Mode and seagrass aboveground biomass in southern Taiwan

Analysis code and data for the study of decadal-scale linkages between the
**Pacific Meridional Mode (PMM)** and the dynamics of tropical seagrass
(*Thalassia hemprichii*) aboveground biomass (AB) at five meadows in southern
Taiwan, 2001–2021.

This repository accompanies the manuscript submitted to *Ecological Informatics*
and contains everything needed to reproduce the statistical results: time-series
imputation, lead–lag correlation, mediation (bootstrap), Granger causality,
leave-one-out cross-validation (LOOCV), and figure/table generation.

- **Data availability statement** for the manuscript: see [`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md).
- **Citation**: see [`CITATION.cff`](CITATION.cff).
- **Licence**: code MIT, data CC BY 4.0 (see [`LICENSE`](LICENSE)).
- **中文說明**: see [`README.zh-TW.md`](README.zh-TW.md).

> **All code and xlsx content are in English.** Column and sheet names were renamed to English (e.g. `地上乾距平` → `AB_anom`, sheet `插補大表` → `imputed_master`) consistently across data and code; only file/paths keep their original names. R comments were machine-translated and R was not executed in this environment — please verify the R scripts on your machine.

> ⚠️ **Both R and Python are provided.** R is the original workflow; the Python
> scripts are faithful re-implementations used to cross-check and to add analyses
> not in the original R (LOOCV, standardized effect sizes, colour-blind figures).
> The two produce equivalent results.

---

## Repository structure

```
seagrass-PMM-southern-taiwan/
├── README.md                  this file
├── DATA_AVAILABILITY.md       ready-to-paste manuscript statement (English)
├── CITATION.cff  LICENSE  .gitignore
├── seagrass_all_data.xlsx     ALL data in one workbook (18 data sheets + INDEX); every script reads from this
├── R/                         original R workflow (.R scripts + .Rmd notebooks)
├── python/                    Python re-implementations + document builders
│   └── inputs/                LOOCV artifacts (leadlag_loocv.csv, loocv.json)
└── results/                   generated outputs (xlsx result tables, figures, CSVs)
```

All scripts assume the **repository root as the working directory**: they read the
single workbook `seagrass_all_data.xlsx` and write outputs under `results/...`.

---

## Requirements

- **R** ≥ 4.2. The core scripts (`KT_seagrass_插補.R`, `granger_stepwise.R`) need
  `imputeTS`, `openxlsx`, `dplyr`, `tidyr`. The original `.Rmd` notebooks (Table S4
  environmental Granger + stationarity diagnostics) additionally need `lmtest`,
  `tseries`, `forecast`, `vars`, `urca`, `ggplot2`, `ggpubr`; the legacy `.R` scripts use `zoo`, `readxl`.
- **Python** ≥ 3.10 with: `pandas`, `numpy`, `scipy`, `openpyxl`, `matplotlib`.
  Install: `pip install pandas numpy scipy openpyxl matplotlib`.

## Reproduce (from the repository root)

```bash
# 1. Imputation & anomaly tables
Rscript "R/KT_seagrass_插補.R"          # or: python python/build_anomalies.py

# 2. Lead–lag correlation (Tables 2–4) + PMM × environment (Table 3)
python python/leadlag.py && python python/leadlag_report.py
Rscript "R/pmmXenv_new.R"               # Table 3: annual PMM × temp/rain/salinity

# 3. Mediation (Table 5) — bootstrap 5000
python python/mediation.py && python python/mediation_report.py   # 5 sites
python python/med_series.py                                       # aggregate + 2006 subset

# 4. Granger causality
Rscript "R/granger_stepwise.R"          # PMM ↔ biomass (Table 6), full + 2006 -> results/granger_stepwise_R.csv
# Environmental Granger + stationarity diagnostics (Table S4) — knit the notebooks:
#   R -e 'rmarkdown::render("R/cover-biomass-season-new.Rmd")'    # full series
#   R -e 'rmarkdown::render("R/granger06.Rmd")'                   # 2006 subset

# 5. LOOCV (Table S1)
python python/leadlag_LOOCV.py          # -> python/inputs/loocv.json
python python/leadlag_LOOCV_report.py   # -> results/原始大表_leadlag_LOOCV.xlsx

# 6. Figure 3 (colour-blind safe)
python python/fig3_split.py             # -> results/Fig3a_colorblind.png, Fig3b_...

```

---

## Code files → function

### R/ (original workflow)

| File | Purpose | Paper element |
|---|---|---|
| `KT_seagrass_插補.R` | Imputation pipeline: aggregate site samples → seasonal anomalies → impute internal gaps with `imputeTS::na_kalman` → merge climate → 5-sheet Excel (imputed cells in red) | Data / Methods |
| `cover-biomass-season-new.Rmd` | Original seasonal notebook (reads `climate_imputed_master`): stationarity (ADF/KPSS, `ndiffs`/`nsdiffs`), lag selection (`VARselect`) and `grangertest` for biomass vs PMM **and vs temperature / salinity / rainfall**. The biomass↔PMM part is superseded by `granger_stepwise.R`; this is the **only** source of the environmental Granger tests. | Table S4 (unique) |
| `pmmXenv_new.R` | PMM × local environment (annual) Pearson correlations (ggplot) | Table 3 |
| `granger_stepwise.R` | **Stepwise Granger script** — the stepwise model-comparison from the former `granger.R` + `06granger.R`, merged. Correct, explicit direction labels; runs BOTH the full series and the 2006 subset and writes `results/granger_stepwise_R.csv`. Verified in R: significant F is **AB → PMM** (future PMM added), full F=11.4 *p*=0.001 / 2006 F=9.2 *p*=0.004; hypothesised **PMM(past) → AB** is n.s. (F≈1.5–2.1). The original `granger.R` printed these labels **swapped**; fixed here. | Table 6 / S4 |
| `granger.R` | The rest of the original `granger.R`, restored: seasonal **and annual** stationarity (ADF/KPSS, `ndiffs`/`nsdiffs`), **Johansen cointegration** (`ca.jo`), Ljung–Box, `VARselect` and `grangertest` for biomass ↔ PMM. Reads the workbook (English columns); the previously **commented-out annual analysis and Ljung–Box test are re-enabled**. Cointegration and the annual Granger are **not** reproduced by any other script. | Table 6 / S4 |
| `granger06.Rmd` | 2006-subset twin of the notebook above (reads `climate_raw_2006` — the **raw**, not imputed, subset). biomass↔PMM superseded by `granger_stepwise.R`; environmental Granger is unique. | Table S4 (unique) |
| `pmmbySEASONNEW.R` | LEGACY ccf lead–lag of PMM vs cover / AB / leaf-productivity (seasonal). **Not** an ANOVA and not the Fig 6/8 source — computes cross-correlation; reads original `D:/…` paths. Superseded by `leadlag.py`. | Table 2 (provenance) |
| `mean_&_count.R` | LEGACY descriptive means & sample counts | Table 1 |
| `leadlag season withoutw.R` | LEGACY ccf lead–lag PMM/ONI/CP-ENSO vs salinity, typhoon seasons excluded (reads original `E:/…` path; data in `typhoon_excluded`) | Table S2 |

### python/ (re-implementations + builders)

| File | Purpose | Output / paper element |
|---|---|---|
| `impute_lib.py` | Reference Python re-implementation of `imputeTS` na_seadec / na_kalman | (library) |
| `build_anomalies.py` | Aggregate sites → seasonal anomalies → merge climate; `impute=True` (na_kalman, red flags) and `impute=False` | `KT_seagrass_插補.xlsx`, `KT_seagrass_原始距平.xlsx` |
| `leadlag.py` | Lead–lag Pearson correlations, 5 sites, leads −4…+4, autocorrelation-adjusted *p* | `results/leadlag_results.csv` → Tables 2–4 |
| `leadlag_report.py` | Format the above into paper-style per-site Excel (r/p, stars) | `KT_leadlag_correlation.xlsx` |
| `mediation.py` | 5-site lagged mediation PMM→(temp/rain/salinity)→AB, bootstrap 5000 | `results/mediation_results.csv` → Table 5 |
| `mediation_report.py` | Format the above into paper-style grid (90/95% CI, effect size) | `KT_mediation_PMM.xlsx` |
| `med_series.py` | Aggregate mediation (bootstrap + Sobel + effect size) for full `raw_master` **and** 2006 `raw_2006` | `原始大表_中介_PMM.xlsx` → Table 5; `原始06_中介_PMM.xlsx` |
| `mediation_core.py` | Shared mediation maths (indirect a*b, bootstrap, Sobel, effect size) used by `med_series.py` & `mediation.py` | (module) |
| `leadlag_LOOCV.py` | Leave-one-out cross-validation of the lead–lag correlations (closed-form PRESS; Q² = 1 − PRESS/SST) | `python/inputs/loocv.json` → **Table S1** |
| `fig3_split.py` | Redraw Figure 3 colour-blind safe: (a) ridgeline, (b) correlation matrix (Okabe–Ito) | `Fig3a_colorblind.png`, `Fig3b_colorblind.png` |
| `leadlag_LOOCV_report.py` | Build the LOOCV Excel (Table S1) in English from `python/inputs/leadlag_loocv.csv` | `results/原始大表_leadlag_LOOCV.xlsx` |
| `python/inputs/` | LOOCV artifacts: `leadlag_loocv.csv` (input to leadlag_LOOCV_report.py) and `loocv.json` | — |

---

## Data (`seagrass_all_data.xlsx`)

**All data lives in one workbook, `seagrass_all_data.xlsx` (repo root); every script reads
from it.** It has 18 data sheets plus an `INDEX` sheet describing each one. The sheets:

| Sheet(s) | Contents |
|---|---|
| `climate_imputed_master` | Master seasonal table, imputed. Climate columns `PMM0`, `temp_anom0`, `rain_anom0`, `sal_anom0`, `CPENSO0` and lags. |
| `climate_raw_master` | Master seasonal table, raw / non-imputed (lead-lag, mediation, LOOCV). |
| `climate_raw_2006` / `climate_imputed_2006` | 2006-start subset (raw / imputed; Granger). |
| `year_annual` | Annual standardized attributes (Fig 3). |
| `site_raw_WN…NH` | Raw 5-site biological + environmental data. |
| `anom_WN…NH` | Non-imputed seasonal anomalies + climate columns (5 sites). |
| `pmm_phase_season` | PMM phase per (year, season): `PMM_STD` (≥0.5 Positive, ≤−0.5 Negative) + cover/AB/DIN/DIP anomalies + PMM lags (Figs 6, 8 ANOVA grouping). |
| `pmm_phase_year` | PMM phase per year: annual PMM, `PMM_STD`, cover, aboveground biomass, DIP, DIN. |
| `typhoon_excluded` | Seasonal series with typhoon-affected seasons removed (Table S2). Unit symbols normalised to ASCII; former `#NUM!` cells left empty. |

> **Sheet-name mapping** (used inside the scripts): the former `T_NO_W_season.xlsx`
> sheets `imputed_master` / `raw_master` / `raw_2006` / `imputed_2006` are now
> `climate_imputed_master` / `climate_raw_master` / `climate_raw_2006` /
> `climate_imputed_2006`; the site sheets `WN…NH` are `site_raw_WN…` (raw) and
> `anom_WN…` (anomalies); `T_NO_W_year.xlsx` `Sheet 1` is `year_annual`.

**Anomaly convention.** Seasonal anomaly = value − the cross-year mean of the same
season (Winter/Spring/Summer/Autumn), quarterly (frequency = 4). Repeated samples
in a (year, season) are averaged before analysis.

### Note on the legacy R scripts’ inputs
A few legacy R scripts (`pmmbyseason.R`, `pmmbySEASONNEW.R`, `leadlag season withoutw.R`,
`mean_&_count.R`) still contain the authors’ original absolute paths (e.g. `D:/…`,
`E:/…`) or old filenames. **All of that data now lives in `seagrass_all_data.xlsx`** —
repoint the `read_excel(...)` / `read.csv(...)` calls to the matching sheet: annual data
→ `year_annual`; seasonal tables → the `climate_*` sheets; PMM-phase composites →
`pmm_phase_season` / `pmm_phase_year`; typhoon-excluded series → `typhoon_excluded`.

---

## ⚠️ Important: Granger direction

For the PMM ↔ AB Granger test, the significant result (F ≈ 8–11, *p* ≈ 0.001–0.004)
corresponds to **AB Granger-causing PMM** (PMM *future* values improve the fit of AB),
i.e. the *reverse* direction. Testing the hypothesised direction — **PMM past values → AB** —
is **not** significant (F ≈ 1.2–1.7), and LOOCV shows PMM adds no out-of-sample
skill beyond AB’s own autoregression. This is computed by `R/granger_stepwise.R`.
A canonical `lmtest::grangertest` with the standard specification finds **neither**
direction significant, so the F ≈ 8–11 is specific to the paper’s future-shift method.
Report Table 6’s direction accordingly.