# 太平洋經向模態（PMM）與台灣南部海草地上生物量分析

本 repository 為研究論文的分析程式與資料，主題為 **太平洋經向模態（PMM）** 與台灣南部
五個樣點（2001–2021）熱帶海草（*Thalassia hemprichii*）地上生物量（AB）之十年際關聯。

內容涵蓋:時間序列插補、lead–lag 相關、中介分析（bootstrap）、Granger 因果、留一交叉
驗證（LOOCV），以及圖表產生。R 與 Python 兩種實作都有提供。

- **Data Availability**:[`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md)
- **引用**:[`CITATION.cff`](CITATION.cff)
- **授權**:程式 MIT、資料 CC BY 4.0（見 [`LICENSE`](LICENSE)）
- **English**:[`README.md`](README.md)

---

## 資料夾結構

```
├── README.md
├── README.zh-TW.md
├── DATA_AVAILABILITY.md
├── CITATION.cff   LICENSE   .gitignore
├── seagrass_all_data.xlsx     全部資料集中在這一個檔（18 資料分頁＋INDEX）
├── R/                         R 腳本與 notebook
├── python/                    Python 腳本
│   └── inputs/                LOOCV 輸入
└── results/                   產出的表、圖、csv
```

分析腳本讀根目錄的 `seagrass_all_data.xlsx`，輸出寫到 `results/`。請以 repository
根目錄為工作目錄執行。

---

## 需求

- **R** ≥ 4.2 —— 核心腳本:`imputeTS`, `openxlsx`, `dplyr`, `tidyr`；notebook 另需
  `lmtest`, `tseries`, `forecast`, `vars`, `urca`, `ggplot2`, `ggpubr`。
- **Python** ≥ 3.10 —— `pandas numpy scipy openpyxl matplotlib`。

## 執行方式（於 repository 根目錄）

```bash
# 插補與距平表
Rscript "R/KT_seagrass_impute.R"          # 或:python python/build_anomalies.py

# lead–lag 相關（Table 2–4）＋ PMM × 環境（Table 3）
python python/leadlag.py && python python/leadlag_report.py
Rscript "R/pmmXenv_new.R"

# 中介（Table 5）
python python/mediation.py && python python/mediation_report.py
python python/med_series.py

# Granger 因果（Table 6 / S4）
Rscript "R/granger_stepwise.R"
Rscript "R/granger.R"

# LOOCV（Table S1）
python python/leadlag_LOOCV.py && python python/leadlag_LOOCV_report.py

# Figure 3
python python/fig3_split.py
```

---

## 各程式在做什麼

### R/

| 檔案 | 說明 | 對應 |
|---|---|---|
| `KT_seagrass_impute.R` | 插補流程:聚合各站樣本 → 季節距平 → `imputeTS::na_kalman` 補內部缺口 → 併氣候 → 輸出 Excel（插補值標紅字） | 資料/方法 |
| `granger_stepwise.R` | PMM 與 biomass 距平的逐步 Granger 因果（完整序列＋2006 子集）；輸出 `results/granger_stepwise_R.csv` | Table 6 |
| `granger.R` | PMM 對 biomass 的定態（ADF/KPSS）、Johansen 共整合、落後選擇與 Granger 檢定，季與年兩個尺度 | Table 6 / S4 |
| `cover-biomass-season-new.Rmd` | 季節尺度定態、落後選擇，以及 biomass 對 PMM、溫度、鹽度、雨量的 Granger 檢定 | Table 4 / S4 |
| `granger06.Rmd` | 同上，針對 2006 起始子集 | Table S4 |
| `pmmXenv_new.R` | PMM 對當地溫度/雨量/鹽度的年尺度 Pearson 相關 | Table 3 |
| `pmmbySEASONNEW.R` | PMM 對 cover / biomass / 葉生產力的交叉相關（lead–lag） | Table 2 |
| `leadlag season withoutw.R` | 氣候指數對鹽度的 lead–lag 相關，排除颱風季 | Table S2 |
| `mean_&_count.R` | 各站年均值、範圍與樣本數 | Table 1 |

> `pmmbySEASONNEW.R`、`leadlag season withoutw.R`、`mean_&_count.R` 使用作者原始的資料檔（未包含在本 repo）。

### python/

| 檔案 | 說明 | 產出 |
|---|---|---|
| `impute_lib.py` | 季節插補函式庫（na_seadec / na_kalman） | （模組） |
| `build_anomalies.py` | 聚合各站 → 季節距平 → 併氣候（插補與未插補兩版） | `KT_seagrass_imputed.xlsx`、`KT_seagrass_raw_anom.xlsx` |
| `leadlag.py` | 五站 lead–lag Pearson 相關（領先/落後 −4…+4，自相關校正 p） | `results/leadlag_results.csv` → Table 2–4 |
| `leadlag_report.py` | 把 lead–lag 結果排成論文格式 Excel | `KT_leadlag_correlation.xlsx` |
| `mediation.py` | 五站落後中介 PMM→(溫度/雨量/鹽度)→biomass，bootstrap 5,000 | `results/mediation_results.csv` → Table 5 |
| `mediation_report.py` | 把中介結果排成論文格式格子（CI、效果量） | `KT_mediation_PMM.xlsx` |
| `med_series.py` | 彙總中介（bootstrap＋Sobel＋效果量），完整與 2006 兩序列 | `mediation_PMM_master.xlsx`、`mediation_PMM_2006.xlsx` |
| `mediation_core.py` | 共用中介數學（間接效果、bootstrap、Sobel、效果量） | （模組） |
| `leadlag_LOOCV.py` | lead–lag 相關的留一交叉驗證（PRESS；Q²=1−PRESS/SST） | `python/inputs/loocv.json` → Table S1 |
| `leadlag_LOOCV_report.py` | 產生 LOOCV Excel | `results/leadlag_LOOCV_master.xlsx` |
| `fig3_split.py` | Figure 3:色盲友善 ridgeline 與相關矩陣（Okabe–Ito） | `results/Fig3a_colorblind.png`、`Fig3b_colorblind.png` |

---

## 資料（`seagrass_all_data.xlsx`）

一個 workbook，18 個資料分頁＋一個 `INDEX` 分頁說明各分頁。

| 分頁 | 內容 |
|---|---|
| `climate_imputed_master` | 主季節表（插補）；氣候欄 `PMM0`、`temp_anom0`、`rain_anom0`、`sal_anom0`、`CPENSO0` 及落後 |
| `climate_raw_master` | 主季節表（未插補；lead–lag、中介、LOOCV 用） |
| `climate_raw_2006` / `climate_imputed_2006` | 2006 起始子集（未插補/插補） |
| `year_annual` | 年尺度屬性（Fig 3 與年尺度分析） |
| `site_raw_WN…NH` | 五站原始資料 |
| `anom_WN…NH` | 五站季節距平＋氣候欄 |
| `pmm_phase_season` / `pmm_phase_year` | PMM 相位分類（季/年；Fig 6、8） |
| `typhoon_excluded` | 去除颱風季的季節序列（Table S2） |

**距平定義:** 季節距平 = 該季值 − 同一季（冬/春/夏/秋）跨年平均（季頻）。同一（年,季）的
重複樣本先取平均。

---
