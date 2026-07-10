# pmmbySEASONNEW.R - LEGACY. ccf lead-lag of PMM vs cover / aboveground biomass / leaf
# productivity (seasonal grouping). NOT an ANOVA and NOT the Fig 6/8 source - it computes
# cross-correlation (ccf, lag.max=8) and plots it. Superseded by python/leadlag.py.
# Reads the authors' original absolute paths (D:/...), not the shipped workbook. Kept as
# lead-lag method provenance (cf. Table 2). Older monthly-grouped twin pmmbyseason.R removed.
# clear the workspace, then set variables
rm(list=ls())
library(dplyr)
library(ggplot2)
library(readxl)
library(zoo) # moving averages        
#classifyandmerge
data <- read_excel("D:/summer program/KT seagrass.xlsx", sheet = "bio Mean for leadlag")
data2 <- read_excel("D:/summer program/PMM INDEX.xlsx", sheet = "season")
combined <- left_join(data, data2, by = "YS")

new <- combined %>%
    group_by(factor(YS, levels = unique(YS))) %>%
    summarise_all(mean, na.rm = TRUE)

coverscale <- scale(new$cover, center = TRUE, scale = TRUE)
abovedryscale <- scale(new$`aboveground biomass`, center = TRUE, scale = TRUE)
productivityscale <- scale(new$`leaf productivity`, center = TRUE, scale = TRUE)
new_scale <- cbind(new, coverscale, abovedryscale, productivityscale)
names(new_scale)[names(new_scale) == 'factor(YS, levels = unique(YS))'] <- 'ys'
names(new_scale)

select <- select(new_scale, index, coverscale, abovedryscale, productivityscale, ys)
select

my.ccf <- ccf(select$index,select$coverscale, na.action = na.exclude, lag.max=8, plot=0)
plot(my.ccf, col = "green", t = "b", ylim = c(-0.7, 0.7), pch = 16, 
     las=1, xlab="PMM", ylab="CCF", main="lead-lag PMM season")

par(new = TRUE)
my.ccf2 <- ccf(select$index,select$abovedryscale, na.action = na.exclude, lag.max=8, plot=0)
plot(my.ccf2, col = "red", t = "b", ylim = c(-0.7, 0.7), pch = 16, 
     las=1, xlab="PMM", ylab="CCF", main="lead-lag PMM season")

par(new = TRUE)
my.ccf3 <- ccf(select$index,select$productivityscale, lag.max=8, plot=0, na.action = na.exclude)
plot(my.ccf3, col = "blue", t = "b", ylim = c(-0.7, 0.7), pch = 16, 
     las=1, xlab="PMM", ylab="CCF", main="lead-lag PMM season")

abline(h = 0, col = "black")
legend("topright", legend=c("cover","abovedry", "productivity"), col=c("green", "red", "blue"),lty=1,lwd=2)   

my.ccf
my.ccf2
my.ccf3

