# 太平洋經向模態（PMM）與台灣南部海草地上生物量分析

本 repository 為研究論文的分析程式與資料，主題為 **太平洋經向模態（PMM）** 與台灣南部五個樣點（2001–2021）熱帶海草（*Thalassia hemprichii*）地上生物量（AB）之十年際關聯。

> 這是英文版 `README.md` 的中文對照版。**為配合期刊要求，所有程式碼與 xlsx 資料的內容都已改成英文**（僅檔名／路徑保留原樣）；欄名、分頁名也已英文化，程式與資料一致。R 腳本的註解為機器翻譯（可能較生硬），且本環境無法執行 R，**R 部分請在你本機跑過驗證**。

## 資料夾結構

```
seagrass-PMM-southern-taiwan/
├── README.md                  英文版說明（期刊用）
├── README.zh-TW.md            本檔（中文對照）
├── DATA_AVAILABILITY.md       可直接貼進論文的 Data Availability 英文段落
├── CITATION.cff  LICENSE  .gitignore
├── seagrass_all_data.xlsx     全部資料集中在這一個檔（18 資料分頁＋INDEX）,所有程式都讀它
├── R/                         原始 R 工作流（.R 腳本 + .Rmd notebook）
├── python/                    Python 重寫版＋工具
│   └── inputs/                LOOCV 產物(leadlag_loocv.csv、loocv.json)
└── results/                   產出（xlsx 表、圖、csv）
```

所有腳本都假設**以 repository 根目錄為工作目錄**（讀根目錄的 `seagrass_all_data.xlsx`，輸出寫到 `results/...`）。新增三個分頁：`pmm_phase_season`、`pmm_phase_year`（Fig 6/8 的 PMM 相位分組）、`typhoon_excluded`（Table S2 去颱風序列）。

## 需求

- **R** ≥ 4.2:核心腳本(`KT_seagrass_插補.R`、`granger_stepwise.R`)需 `imputeTS`, `openxlsx`, `dplyr`, `tidyr`;原始 `.Rmd` notebook(Table S4 環境 Granger + 定態診斷)另需 `lmtest`, `tseries`, `forecast`, `vars`, `urca`, `ggplot2`, `ggpubr`;舊版 `.R` 用 `zoo`, `readxl`
- **Python** ≥ 3.10：`pandas numpy scipy openpyxl matplotlib`
- （本版只保留產出統計結果與圖的程式;產生 Word 報告的兩個 .js 已移除）

## 各程式檔對應功能

### R/（原始工作流）

| 檔案 | 功能 | 對應論文 |
|---|---|---|
| `KT_seagrass_插補.R` | 插補流程：聚合→季節距平→`imputeTS::na_kalman` 補內部缺口→併氣候→五分頁 Excel | 資料/方法 |
| `cover-biomass-season-new.Rmd` | 原始季節 notebook（讀 `climate_imputed_master`）:定態(ADF/KPSS)、落後選擇(VARselect)、biomass 對 PMM **及對溫度/鹽度/雨量**的 `grangertest`。biomass↔PMM 已被 `granger_stepwise.R` 取代;此檔是**唯一**的環境因子 Granger 來源。 | Table S4（唯一） |
| `pmmXenv_new.R` | PMM × 當地環境（年）相關 | Table 3 |
| `granger_stepwise.R` | **逐步 Granger 腳本**（原 `granger.R`＋`06granger.R` 的逐步模型比較部分,已合併）。方向標籤已更正並明確標成 X→Y，一次跑「完整序列」與「2006 子集」，輸出 `results/granger_stepwise_R.csv`。R 實跑驗證:顯著的是 **AB→PMM**(加入未來 PMM),完整 F=11.4 p=0.001／2006 F=9.2 p=0.004;論文主張的 **PMM(過去)→AB** 不顯著(F≈1.5–2.1);原 `granger.R` 曾把標籤印反,此處已修正。 | Table 6 / S4 |
| `granger.R` | 原 `granger.R` 的其餘部分(還原):季節**與年**尺度定態(ADF/KPSS、ndiffs)、**Johansen 共整合**(ca.jo)、Ljung–Box、VARselect 與 biomass↔PMM 的 grangertest。讀 workbook(英文欄名);**原本被註解掉的年分析與 Ljung–Box 已重新啟用**。共整合與年 Granger 是其他腳本**沒有**的。 | Table 6 / S4 |
| `pmmbySEASONNEW.R` | 舊版 ccf lead-lag(PMM 對 cover/AB/葉生產力,季節)。**不是 ANOVA、也不是 Fig 6/8 來源** —— 算的是交叉相關;讀原始 `D:/…` 路徑,已被 `leadlag.py` 取代。 | Table 2（溯源） |
| `mean_&_count.R` | 描述統計（均值、樣本數） | Table 1 |
| `leadlag season withoutw.R` | 舊版 ccf lead-lag:PMM/ONI/CP-ENSO 對鹽度,排除颱風季(讀原始 `E:/…` 路徑;資料在 `typhoon_excluded` 分頁) | Table S2 |

### python/（重寫版＋工具）

| 檔案 | 功能 | 產出／對應 |
|---|---|---|
| `impute_lib.py` | `imputeTS` na_seadec/na_kalman 的 Python 參考實作 | （函式庫） |
| `build_anomalies.py` | 聚合站→季節距平→併氣候;`impute=True`(na_kalman、紅字)與 `impute=False` | `KT_seagrass_插補.xlsx`、`KT_seagrass_原始距平.xlsx` |
| `leadlag.py` | lead-lag 相關（五站，領先/落後 −4…+4，自相關校正 p） | `leadlag_results.csv` → Table 2–4 |
| `leadlag_report.py` | 排成論文格式 Excel | `KT_leadlag_correlation.xlsx` |
| `mediation.py` | 五站落後中介，bootstrap 5000 | `mediation_results.csv` → Table 5 |
| `mediation_report.py` | 排成論文格式格子（90/95% CI、效果量） | `KT_mediation_PMM.xlsx` |
| `med_series.py` | 彙總中介(bootstrap＋Sobel＋效果量),同時跑完整 `raw_master` 與 2006 `raw_2006` | `原始大表_中介_PMM.xlsx`、`原始06_中介_PMM.xlsx` |
| `mediation_core.py` | 共用中介數學(a×b、bootstrap、Sobel、效果量),供 `med_series.py`、`mediation.py` 呼叫 | (模組) |
| `leadlag_LOOCV.py` | lead-lag 相關的留一交叉驗證（PRESS 封閉解；Q²=1−PRESS/SST） | `loocv.json` → **Table S1** |
| `leadlag_LOOCV_report.py` | 把 LOOCV 結果排成 Excel（英文） | `原始大表_leadlag_LOOCV.xlsx` |
| `fig3_split.py` | 色盲友善版 Figure 3（(a) ridgeline、(b) 相關矩陣） | `Fig3a/Fig3b_colorblind.png` |

## ⚠️ Granger 方向重要提醒

PMM ↔ AB 的 Granger 檢定中，顯著的（F≈8–11，p≈0.001–0.004）其實是 **AB 領先 PMM**（反向）。論文主張的 **PMM 過去值→AB** 並**不顯著**（F≈1.2–1.7），LOOCV 也顯示 PMM 在 AB 自回歸之外無額外預測力。`granger_stepwise.R` 已把方向明確標成 X→Y（原 `granger.R` 標籤印反，已於合併時修正並刪除原檔）。此外，canonical `lmtest::grangertest` 在標準設定下兩個方向皆**不顯著**，可見 F≈8–11 是論文「未來位移」設定特有。請確保稿件以更正後的方向陳述。

## 授權與資料可用性

- 程式碼：MIT；資料：CC BY 4.0（見 `LICENSE`）
- Data Availability 英文段落見 `DATA_AVAILABILITY.md`（Zenodo DOI + GitHub，兩個佔位待填）
- 引用資訊見 `CITATION.cff`

## 聯絡
通訊作者：**Hsu** · greatbadgreat@gmail.com
