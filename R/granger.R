# granger.R - Time-series diagnostics and Granger-causality tests for PMM <-> seagrass biomass.
#
# Restored from the author's original granger.R. This RE-ENABLES the parts that were
# commented out in the original (the ANNUAL / year-level analysis, the leaf-productivity
# lines, and the Ljung-Box autocorrelation test) and keeps the seasonal stationarity,
# Johansen COINTEGRATION, lag-order selection and grangertest calls -- none of which are
# reproduced by the other scripts. Reads the consolidated workbook with English column
# names. The original HTML-report export has been removed.
#
# The stepwise model-comparison (yt ~ yt-1 + xt-1 + ...) is NOT repeated here; it lives in
# granger_stepwise.R, which writes results/granger_stepwise_R.csv.
#
# Direction: grangertest(y ~ x) tests whether PAST values of x improve the fit of y.
#   biomass ~ pmm  ->  PMM -> biomass ;   pmm ~ biomass  ->  biomass -> PMM.
#   (The significant direction is biomass -> PMM; see granger_stepwise.R and the README.)
#
# NOTE: R was not executed in this environment - please run/verify on your machine.
#       Needs: lmtest, dplyr, openxlsx, vars, tseries, forecast, urca.

library(lmtest); library(dplyr); library(openxlsx)
library(vars); library(tseries); library(forecast); library(urca)

## ============================ SEASONAL (quarterly) ============================
# climate_imputed_master starts with empty 1997-1998 padding rows; the PMM/climate data
# begins 1999 Q1, so we drop the padding and label the series from 1999 (the original
# granger.R used start = c(1999,1)). Seagrass biomass exists only from 2001, so the
# biomass regressions effectively cover 2001-2021 after na.omit.
season <- read.xlsx("seagrass_all_data.xlsx", sheet = "climate_imputed_master")
season <- season[!is.na(season$year) & season$year >= 1999, ]

biomass.timeseries <- ts(season$biomass_anom, start = c(1999, 1), frequency = 4)
oni.timeseries     <- ts(season$ONI0,          start = c(1999, 1), frequency = 4)
pmm.timeseries     <- ts(season$PMM0,          start = c(1999, 1), frequency = 4)
# leaf-productivity anomaly is not carried in the shipped workbook; add a leaf_anom
# column to climate_imputed_master and uncomment to re-enable the leaf analysis:
# leaf.timeseries  <- ts(season$leaf_anom,      start = c(1999, 1), frequency = 4)

# --- Stationarity: ADF + KPSS ---
adf.test(na.omit(biomass.timeseries)); adf.test(na.omit(oni.timeseries)); adf.test(na.omit(pmm.timeseries))
kpss.test(na.omit(biomass.timeseries)); kpss.test(na.omit(oni.timeseries)); kpss.test(na.omit(pmm.timeseries))

# --- Number of differences suggested (ADF / KPSS / seasonal) ---
ndiffs(biomass.timeseries, test = "adf");  ndiffs(oni.timeseries, test = "adf");  ndiffs(pmm.timeseries, test = "adf")
ndiffs(biomass.timeseries, test = "kpss"); ndiffs(oni.timeseries, test = "kpss"); ndiffs(pmm.timeseries, test = "kpss")
nsdiffs(biomass.timeseries); nsdiffs(oni.timeseries); nsdiffs(pmm.timeseries)

# --- First differences ---
biomassdiff <- diff(biomass.timeseries)
pmmdiff     <- diff(pmm.timeseries)

# --- Johansen cointegration test (PMM vs biomass) ---
cointegrating <- dplyr::select(season, PMM0, biomass_anom)
jotest <- ca.jo(cointegrating, type = "trace", K = 2, ecdet = "none", spec = "longrun")
summary(jotest)

# --- Ljung-Box autocorrelation test (restored) ---
Box.test(biomass.timeseries, lag = 10, type = "Ljung-Box")
Box.test(biomassdiff,        lag = 10, type = "Ljung-Box")

# --- Lag-order selection + Granger tests (biomass differenced, PMM in levels) ---
v <- cbind(biomassdiff, pmm.timeseries)
VARselect(y = na.omit(v), lag.max = 8, type = "const")
grangertest(biomassdiff ~ pmm.timeseries, order = 5, data = v)   # PMM -> biomass
grangertest(pmm.timeseries ~ biomassdiff, order = 5, data = v)   # biomass -> PMM
grangertest(biomassdiff ~ pmm.timeseries, order = 1, data = v)
grangertest(pmm.timeseries ~ biomassdiff, order = 1, data = v)

# --- Both series differenced ---
v <- cbind(biomassdiff, pmmdiff)
VARselect(y = na.omit(v), lag.max = 8, type = "const")
grangertest(biomassdiff ~ pmmdiff, order = 2, data = v)
grangertest(pmmdiff ~ biomassdiff, order = 2, data = v)
grangertest(biomassdiff ~ pmmdiff, order = 1, data = v)
grangertest(pmmdiff ~ biomassdiff, order = 1, data = v)

## =============== ANNUAL (year-level) - RESTORED from the commented block ===============
# The original annual analysis read T_NO_W_year.xlsx sheet "insertion master" (annual
# anomalies from 1998, with ONIDJF0 and leaf). The shipped year_annual sheet holds the
# annual attributes for 2001-2021 with PMMANN0 but no ONIDJF0 / leaf-anomaly column, so
# this restores the biomass <-> PMM(annual) part; add ONIDJF0 / leaf columns to extend it.
year <- read.xlsx("seagrass_all_data.xlsx", sheet = "year_annual")

biomass.yearseries <- ts(year$`aboveground biomass`, start = 2001)
pmm.yearseries     <- ts(year$PMMANN0,               start = 2001)
# oni.yearseries   <- ts(year$ONIDJF0,          start = 2001)   # ONIDJF0 not in shipped workbook
# leaf.yearseries  <- ts(year$`leaf productivity`, start = 2001)

# --- Stationarity + differences (annual) ---
adf.test(na.omit(biomass.yearseries));  adf.test(na.omit(pmm.yearseries))
kpss.test(na.omit(biomass.yearseries)); kpss.test(na.omit(pmm.yearseries))
ndiffs(biomass.yearseries, test = "adf");  ndiffs(pmm.yearseries, test = "adf")
ndiffs(biomass.yearseries, test = "kpss"); ndiffs(pmm.yearseries, test = "kpss")

biomassdiff.y <- diff(biomass.yearseries)
pmmdiff.y     <- diff(pmm.yearseries)

# --- Johansen cointegration (annual) ---
cointegrating.y <- dplyr::select(year, PMMANN0, `aboveground biomass`)
jotest.y <- ca.jo(cointegrating.y, type = "trace", K = 2, ecdet = "none", spec = "longrun")
summary(jotest.y)

# --- Lag-order selection + Granger tests (annual) ---
vy <- cbind(biomass.yearseries, pmmdiff.y)
VARselect(y = na.omit(vy), lag.max = 3, type = "const")
grangertest(biomass.yearseries ~ pmmdiff.y, order = 2, data = vy)   # PMM -> biomass (annual)
grangertest(pmmdiff.y ~ biomass.yearseries, order = 2, data = vy)   # biomass -> PMM (annual)
