# Pacific Meridional Mode and seagrass aboveground biomass in southern Taiwan

Analysis code and data for a study of decadal-scale links between the **Pacific
Meridional Mode (PMM)** and tropical seagrass (*Thalassia hemprichii*) aboveground
biomass (AB) at five meadows in southern Taiwan, 2001–2021.

The repository reproduces the statistical results: time-series imputation, lead–lag
correlation, mediation (bootstrap), Granger causality, leave-one-out cross-validation
(LOOCV), and figure/table generation. Both R and Python implementations are included.

- **Data availability statement**: [`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md)
- **Citation**: [`CITATION.cff`](CITATION.cff)
- **Licence**: code MIT, data CC BY 4.0 (see [`LICENSE`](LICENSE))
- **中文說明**: [`README.zh-TW.md`](README.zh-TW.md)

---

## Repository structure

```
├── README.md
├── DATA_AVAILABILITY.md
├── CITATION.cff   LICENSE   .gitignore
├── seagrass_all_data.xlsx     all data in one workbook (18 data sheets + INDEX)
├── R/                         R scripts and notebooks
├── python/                    Python scripts
│   └── inputs/                LOOCV inputs
└── results/                   generated tables, figures and CSVs
```

The analysis scripts read the single workbook `seagrass_all_data.xlsx` and write to
`results/`. Run them from the repository root.

---

## Requirements

- **R** ≥ 4.2 — core scripts: `imputeTS`, `openxlsx`, `dplyr`, `tidyr`; the notebooks
  also use `lmtest`, `tseries`, `forecast`, `vars`, `urca`, `ggplot2`, `ggpubr`.
- **Python** ≥ 3.10 — `pandas numpy scipy openpyxl matplotlib`
  (`pip install pandas numpy scipy openpyxl matplotlib`).

## Reproduce (from the repository root)

```bash
# Imputation & anomaly tables
Rscript "R/KT_seagrass_impute.R"          # or: python python/build_anomalies.py

# Lead–lag correlation (Tables 2–4) + PMM × environment (Table 3)
python python/leadlag.py && python python/leadlag_report.py
Rscript "R/pmmXenv_new.R"

# Mediation (Table 5)
python python/mediation.py && python python/mediation_report.py
python python/med_series.py

# Granger causality (Table 6 / S4)
Rscript "R/granger_stepwise.R"
Rscript "R/granger.R"

# LOOCV (Table S1)
python python/leadlag_LOOCV.py && python python/leadlag_LOOCV_report.py

# Figure 3
python python/fig3_split.py
```

---

## What each script does

### R/

| File | Description | Paper |
|---|---|---|
| `KT_seagrass_impute.R` | Imputation pipeline: aggregate site samples → seasonal anomalies → fill internal gaps with `imputeTS::na_kalman` → merge climate → Excel with imputed cells flagged in red | Data / Methods |
| `granger_stepwise.R` | Stepwise Granger causality between PMM and biomass anomaly, for the full series and the 2006 subset; writes `results/granger_stepwise_R.csv` | Table 6 |
| `granger.R` | Stationarity (ADF/KPSS), Johansen cointegration, lag selection and Granger tests for PMM vs biomass, at seasonal and annual scales | Table 6 / S4 |
| `cover-biomass-season-new.Rmd` | Seasonal stationarity, lag selection and Granger tests of biomass vs PMM, temperature, salinity and rainfall | Tables 4 / S4 |
| `granger06.Rmd` | The same seasonal Granger diagnostics for the 2006-start subset | Table S4 |
| `pmmXenv_new.R` | Annual Pearson correlations of PMM vs local temperature, rainfall and salinity | Table 3 |
| `pmmbySEASONNEW.R` | Cross-correlation (lead–lag) of PMM vs cover, biomass and leaf productivity | Table 2 |
| `leadlag season withoutw.R` | Lead–lag correlation of climate indices vs salinity, typhoon seasons excluded | Table S2 |
| `mean_&_count.R` | Annual mean, range and sample counts per site | Table 1 |

> `pmmbySEASONNEW.R`, `leadlag season withoutw.R` and `mean_&_count.R` use the
> authors' original data files, which are not included in this repository.

### python/

| File | Description | Output |
|---|---|---|
| `impute_lib.py` | Seasonal imputation library (`na_seadec` / `na_kalman`) | (module) |
| `build_anomalies.py` | Aggregate sites → seasonal anomalies → merge climate (imputed and raw) | `KT_seagrass_imputed.xlsx`, `KT_seagrass_raw_anom.xlsx` |
| `leadlag.py` | Lead–lag Pearson correlations for 5 sites (leads −4…+4, autocorrelation-adjusted *p*) | `results/leadlag_results.csv` → Tables 2–4 |
| `leadlag_report.py` | Format lead–lag results into a paper-style Excel | `KT_leadlag_correlation.xlsx` |
| `mediation.py` | 5-site lagged mediation PMM→(temp/rain/salinity)→biomass, bootstrap 5,000 | `results/mediation_results.csv` → Table 5 |
| `mediation_report.py` | Format mediation results into a paper-style grid (CI, effect size) | `KT_mediation_PMM.xlsx` |
| `med_series.py` | Aggregate mediation (bootstrap + Sobel + effect size) for the full and 2006 series | `mediation_PMM_master.xlsx`, `mediation_PMM_2006.xlsx` |
| `mediation_core.py` | Shared mediation maths (indirect effect, bootstrap, Sobel, effect size) | (module) |
| `leadlag_LOOCV.py` | Leave-one-out cross-validation of the lead–lag correlations (PRESS; Q² = 1 − PRESS/SST) | `python/inputs/loocv.json` → Table S1 |
| `leadlag_LOOCV_report.py` | Build the LOOCV Excel | `results/leadlag_LOOCV_master.xlsx` |
| `fig3_split.py` | Figure 3: colour-blind ridgeline and correlation matrix (Okabe–Ito) | `results/Fig3a_colorblind.png`, `Fig3b_colorblind.png` |

---

## Data (`seagrass_all_data.xlsx`)

One workbook with 18 data sheets plus an `INDEX` sheet describing each.

| Sheet(s) | Contents |
|---|---|
| `climate_imputed_master` | Master seasonal table, imputed; climate columns `PMM0`, `temp_anom0`, `rain_anom0`, `sal_anom0`, `CPENSO0` and lags |
| `climate_raw_master` | Master seasonal table, raw (lead–lag, mediation, LOOCV) |
| `climate_raw_2006` / `climate_imputed_2006` | 2006-start subset (raw / imputed) |
| `year_annual` | Annual attributes (Fig 3 and the annual analyses) |
| `site_raw_WN…NH` | Raw data for the five sites |
| `anom_WN…NH` | Seasonal anomalies + climate columns for the five sites |
| `pmm_phase_season` / `pmm_phase_year` | PMM phase classification per season / year (Figs 6, 8) |
| `typhoon_excluded` | Seasonal series with typhoon seasons removed (Table S2) |

**Anomaly convention:** seasonal anomaly = value − the cross-year mean of the same
season (Winter/Spring/Summer/Autumn, quarterly). Repeated samples within a
(year, season) are averaged first.

---
