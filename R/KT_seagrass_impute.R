# ============================================================
# KT_seagrass_impute.R
# Source: seagrass_all_data.xlsx, sheets site_raw_WN/DL/DH/NL/NH (biological + environmental indicators)
#         T_NO_W_season.xlsx, sheet imputed_master (climate: PMM, temperature anomaly, rainfall anomaly)
# Workflow:
#   1. Average multiple samples within the same (year, seasonI) -> one row per season
#   2. Indicator anomaly (incl. Salinity) = current-season value minus that seasonI across-year mean
#   3. Impute internal gaps with imputeTS (NA between first and last observation); do not extrapolate before monitoring begins, keep blank
#   4. Merge climate columns PMM0 / temp_anom0 / rain_anom0 (same for every site), timeline 1999 -> latest
#   5. Output 5 sheets; imputed site values are marked in red
# Method: by cross-validation na_kalman is slightly better than na_seadec; default is na_kalman (switch to na_seadec below)
# ============================================================
library(openxlsx); library(imputeTS); library(dplyr); library(tidyr)

site_file <- "seagrass_all_data.xlsx"
clim_file <- "seagrass_all_data.xlsx"
outfile   <- "results/KT_seagrass_imputed_R.xlsx"

sheets     <- c("WN","DL","DH","NL","NH")
indicators <- c("cover(%)","leaf_prod(mg shoot-1 day-1)","AB(g100cm-2)","BB(g100cm-2)",
                "shoot_AB(g)","DIP (μM)","DIN (μM)","Salinity")
anom_name  <- c("cover(%)"="cover_anom","leaf_prod(mg shoot-1 day-1)"="leaf_prod_anom",
                "AB(g100cm-2)"="AB_anom","BB(g100cm-2)"="BB_anom","shoot_AB(g)"="shoot_AB_anom",
                "DIP (μM)"="DIP_anom","DIN (μM)"="DIN_anom","Salinity"="sal_anom")
clim_cols  <- c("PMM0","temp_anom0","rain_anom0","CPENSO0")   # PMM, temperature anomaly, rainfall anomaly (lag 0)
season_lv  <- c("Winter","Spring","Summer","Autumn")
START_YEAR <- 1999

# ---- climate data (shared by all sites) ----
climraw <- read.xlsx(clim_file, sheet = "climate_imputed_master")
clim <- climraw[!is.na(climraw$year), c("year","seasonⅠ", clim_cols)]
clim <- clim[!duplicated(clim[c("year","seasonⅠ")]), ]
clim_has <- apply(clim[clim_cols], 1, function(z) any(!is.na(z)))
END_YEAR <- max(c(clim$year[clim_has],
                  sapply(sheets, function(sh){ r<-read.xlsx(site_file,sheet=paste0("site_raw_",sh)); max(r$year[!is.na(r$year)]) })))

# Impute internal gaps only (between the first and last observation)
impute_internal <- function(x) {
  obs <- which(!is.na(x))
  if (length(obs) < 2) return(list(val=x, imp=rep(FALSE,length(x))))
  f<-min(obs); l<-max(obs); xx<-x
  filled <- na_kalman(ts(xx, frequency=4))          # <- main method; switch to na_seadec(ts(xx,frequency=4)) if desired
  imp <- rep(FALSE,length(x))
  for (i in f:l) if (is.na(x[i])) { xx[i]<-filled[i]; imp[i]<-TRUE }
  list(val=as.numeric(xx), imp=imp)
}

wb <- createWorkbook()
redStyle  <- createStyle(fontColour="#C00000")
hdrStyle  <- createStyle(textDecoration="bold", fontColour="#FFFFFF", fgFill="#2E7D7B", halign="center", border="TopBottomLeftRight")
climHdr   <- createStyle(textDecoration="bold", fontColour="#FFFFFF", fgFill="#6B8E23", halign="center", border="TopBottomLeftRight")

for (sh in sheets) {
  raw <- read.xlsx(site_file, sheet=paste0("site_raw_",sh)); raw <- raw[!is.na(raw$year), ]
  grid <- expand.grid(seasonⅠ=season_lv, year=START_YEAR:END_YEAR, stringsAsFactors=FALSE)[,c("year","seasonⅠ")]
  grid <- grid[order(grid$year, match(grid$seasonⅠ, season_lv)), ]
  out <- grid; redcells <- list(); colpos <- 2
  for (ind in indicators) {
    agg <- raw %>% group_by(year, seasonⅠ) %>%
      summarise(v = if (all(is.na(.data[[ind]]))) NA_real_ else mean(.data[[ind]], na.rm=TRUE), .groups="drop")
    x <- grid %>% left_join(agg, by=c("year","seasonⅠ")) %>% pull(v)
    smean <- tapply(x, match(grid$seasonⅠ, season_lv), function(v) mean(v, na.rm=TRUE))
    res <- impute_internal(x)
    out[[ind]] <- round(res$val, 4)
    out[[anom_name[[ind]]]] <- round(res$val - smean[as.character(match(grid$seasonⅠ, season_lv))], 4)
    redcells[[length(redcells)+1]] <- list(rows=which(res$imp)+1, cols=c(colpos+1, colpos+2))
    colpos <- colpos + 2
  }
  # merge climate (same for every site)
  out <- out %>% left_join(clim, by=c("year","seasonⅠ"))
  for (cc in clim_cols) out[[cc]] <- round(out[[cc]], 4)

  addWorksheet(wb, sh); writeData(wb, sh, out, headerStyle=hdrStyle)
  nind <- ncol(out) - length(clim_cols)
  addStyle(wb, sh, climHdr, rows=1, cols=(nind+1):ncol(out), gridExpand=TRUE, stack=TRUE)
  freezePane(wb, sh, firstActiveRow=2, firstActiveCol=3)
  setColWidths(wb, sh, cols=1:ncol(out), widths=c(7,9, rep(15, ncol(out)-2)))
  for (rc in redcells) if (length(rc$rows)>0)
    addStyle(wb, sh, redStyle, rows=rc$rows, cols=rc$cols, gridExpand=TRUE, stack=TRUE)
}
saveWorkbook(wb, outfile, overwrite=TRUE)
cat("output done: ", outfile, " (", START_YEAR, "-", END_YEAR, ")\n")
