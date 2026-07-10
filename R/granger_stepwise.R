# granger_stepwise.R - Stepwise Granger causality between PMM and seagrass biomass anomaly.
# Merges granger.R + 06granger.R: runs BOTH the full series (climate_imputed_master) and the
# 2006-start subset (climate_imputed_2006) in one script.

library(openxlsx); library(dplyr)

compare_stepwise_with_shift <- function(data, y_col, x_col, k = 1, lead = TRUE) {
  df <- data.frame(y = data[[y_col]])
  for (i in 1:k) df[[paste0("y_lag", i)]] <- dplyr::lag(data[[y_col]], i)
  for (i in 1:k) df[[paste0("x_lag", i)]] <- if (lead) dplyr::lag(data[[x_col]], i) else dplyr::lead(data[[x_col]], i)
  df <- na.omit(df)
  models <- list(); model_vars <- list(); model_formulas <- character()
  model_vars[[1]] <- "y_lag1"; model_formulas[1] <- "y ~ y_lag1"; models[[1]] <- lm(y ~ y_lag1, data = df)
  model_vars[[2]] <- c("y_lag1","x_lag1"); model_formulas[2] <- "y ~ y_lag1 + x_lag1"; models[[2]] <- lm(y ~ y_lag1 + x_lag1, data = df)
  queue <- list(c("y_lag1","x_lag1")); mc <- 2
  order_vars <- function(v){ y<-grep("^y_lag",v,value=TRUE); y<-y[order(as.numeric(gsub("y_lag","",y)))]
                             x<-grep("^x_lag",v,value=TRUE); x<-x[order(as.numeric(gsub("x_lag","",x)))]; c(y,x) }
  while (length(queue) > 0 && mc < 100) {
    cur <- queue[[1]]; queue <- queue[-1]
    myl <- suppressWarnings(max(as.numeric(gsub("y_lag","",grep("^y_lag",cur,value=TRUE))),0))
    mxl <- suppressWarnings(max(as.numeric(gsub("x_lag","",grep("^x_lag",cur,value=TRUE))),0))
    for (nv in c(if (myl<k) paste0("y_lag",myl+1), if (mxl<k) paste0("x_lag",mxl+1))) {
      new_vars <- order_vars(c(cur,nv)); key <- paste(new_vars,collapse=",")
      if (!key %in% sapply(model_vars,paste,collapse=",")) {
        mc <- mc + 1; model_vars[[mc]] <- new_vars
        f <- paste("y ~", paste(new_vars,collapse=" + ")); model_formulas[mc] <- f
        models[[mc]] <- lm(as.formula(f), data = df); queue <- c(queue, list(new_vars))
      }
    }
  }
  ci <- data.frame()
  for (i in seq_along(models)) for (j in seq_along(models)) {
    if (i <= j) next
    d_ij <- setdiff(model_vars[[i]], model_vars[[j]]); d_ji <- setdiff(model_vars[[j]], model_vars[[i]])
    if (length(d_ij) == 1 && length(d_ji) == 0) {
      comp <- anova(models[[j]], models[[i]])
      ci <- rbind(ci, data.frame(mod_smaller=j, mod_larger=i, formula_smaller=model_formulas[j],
        formula_larger=model_formulas[i], added_var=d_ij[1], F_value=comp$`F`[2], p_value=comp$`Pr(>F)`[2]))
    }
  }
  if (nrow(ci) > 0) ci <- ci[order(ci$mod_smaller, ci$mod_larger), ]
  list(k=k, lead=lead, comparison_info=ci)
}

run_sheet <- function(sheet, label) {
  season <- read.xlsx("seagrass_all_data.xlsx", sheet = sheet)
  leads <- lapply(1:4, function(k) compare_stepwise_with_shift(season, "biomass_anom", "PMM0", k=k, lead=TRUE))
  lags  <- lapply(1:4, function(k) compare_stepwise_with_shift(season, "biomass_anom", "PMM0", k=k, lead=FALSE))
  out <- data.frame()
  emit <- function(res_list, direction) {
    cat(sprintf("\n===== %s | %s =====\n", label, direction))
    for (k in 1:4) { ci <- res_list[[k]]$comparison_info
      if (nrow(ci) > 0) { cat(sprintf("-- lag %d --\n", k)); print(ci[,c("formula_smaller","added_var","F_value","p_value")], row.names=FALSE)
        out <<- rbind(out, cbind(series=label, direction=direction, k=k, ci)) } }
  }
  emit(leads, "PMM->biomass (PMM leads; add PMM PAST value)")
  emit(lags,  "biomass->PMM (biomass leads; add PMM FUTURE value)")
  out
}

all <- rbind(run_sheet("climate_imputed_master", "full 2001-2021"),
             run_sheet("climate_imputed_2006",   "2006-2021 subset"))
dir.create("results", showWarnings = FALSE)
