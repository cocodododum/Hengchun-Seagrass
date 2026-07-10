# leadlag season withoutw.R - LEGACY lead-lag with typhoon seasons excluded (Table S2); references seasonwithoutp.csv (cf. data/NO_W_typhoon.xlsx).

library(dplyr)
library(ggplot2)
library(openxlsx)

#classifyandmerge
seagrass <- read.csv("E:/summer program/data/seasonwithoutp.csv")



pmmscale <- scale(seagrass$PMM, center = TRUE, scale = TRUE)
oniscale <- scale(seagrass$ONI, center = TRUE, scale = TRUE)
cpensoscale <- scale(seagrass$CPENSO, center = TRUE, scale = TRUE)
TEMPscale<- scale(seagrass$TX, center = TRUE, scale = TRUE)
RAINscale<- scale(seagrass$PP, center = TRUE, scale = TRUE)
SALscale<- scale(seagrass$Salinity, center = TRUE, scale = TRUE)

select <- cbind(seagrass, pmmscale, oniscale, cpensoscale, TEMPscale, RAINscale, SALscale)


my.ccf <- ccf(select$pmmscale, select$SALscale, na.action = na.exclude, lag.max=7, plot=0)
plot(my.ccf, col = "#00BE67", t = "l", ylim = c(-0.7, 0.7), pch = 16, 
     las=1, xlab="Climate lead (season)                                      Salinity lead (season)", ylab="CCF", main="Lead-Lag Correlation Salinity X Climate index")

par(new = TRUE)
my.ccf2 <- ccf(select$oniscale, select$SALscale, na.action = na.exclude, lag.max=7, plot=0)
plot(my.ccf2, col = "red", t = "l", ylim = c(-0.7, 0.7), pch = 16, 
     las=1, xlab="Climate lead (season)                                      Salinity lead (season)", ylab="CCF", main="Lead-Lag Correlation Salinity X Climate index")

par(new = TRUE)
my.ccf3 <- ccf(select$cpensoscale, select$SALscale, lag.max=7, plot=0, na.action = na.exclude)
plot(my.ccf3, col = "blue", t = "l", ylim = c(-0.7, 0.7), pch = 16, 
     las=1, xlab="Climate lead (season)                                      Salinity lead (season)", ylab="CCF", main="Lead-Lag Correlation Salinity X Climate index")


abline(h = 0, col = "black")
legend("topright", legend=c("PMM","ONI", "CPENSO"), col=c("#00BE67", "red", "blue"),lty=1,lwd=2, cex = 0.7)   



my.ccf
my.ccf2
my.ccf3
