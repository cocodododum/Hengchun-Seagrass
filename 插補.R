library(lmtest)
library(dplyr)
library(ggplot2)
library(openxlsx)
library(vars)
library(tseries)
library(forecast)


#季節插補
library(imputeTS)
season <- read.xlsx("C:/Users/isisg/OneDrive/Desktop/summer program/hdd/new data/T_NO_W_season.xlsx", sheet = '颱風插補')


biomass_na <- na_kalman(season$地下乾距平)
ggplot_na_imputations(season$地下乾距平, biomass_na)


biomass_seadec <- na_seadec(season$地下乾距平)
ggplot_na_imputations(season$地下乾距平, biomass_seadec)


#鏈式方程多重插補法
library(mice)
multiple <- read.xlsx("C:/Users/isisg/OneDrive/Desktop/summer program/hdd/new data/T_NO_W_season.xlsx")
mice.data <- mice(multiple,
                  m = 1,           # 產生三個被填補好的資料表
                  maxit = 100,      # max iteration
                  method = "cart", # 使用CART決策樹，進行遺漏值預測
                  seed = 500)      # set.seed()，令抽樣每次都一樣
micedata1 <- complete(mice.data, 1)
write.csv(micedata1, "C:/Users/isisg/OneDrive/Desktop/mice.csv")

#kNN
library(VIM)
knn.data <- kNN(multiple, k=3)
knn.data


