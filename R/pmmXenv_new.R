# pmmXenv_new.R - PMM x local environment (annual) Pearson correlations with ggplot; supports Table 3.
rm(list=ls())
library(dplyr)
library(ggplot2)
library(openxlsx)
library(ggpubr)


data <- read.xlsx("seagrass_all_data.xlsx", sheet = "year_annual")


AG_biomass_scale <- scale(data$AG_biomass, center = TRUE, scale = TRUE)

new_scale <- cbind(data, AG_biomass_scale)

datafilter <- filter(new_scale, year>2000, year<2022)

ggplot(data = datafilter, mapping = aes(x = year, y = PMMANN0, group = 1)) + 
  geom_bar(stat = "identity", aes(fill="PMM"), color="blue", width = 0.5) + 
  geom_line(mapping = aes(y = AG_biomass_scale, color="aboveground biomass\n anomaly STD"), size=1.5) + 
  scale_color_manual(name = "Biological Index", values = c("aboveground biomass\n anomaly STD" = "#F8766D")) + 
  scale_fill_manual(name = "Climate Index", values = c("PMM" = "blue")) + 
  scale_y_continuous("PMM", sec.axis = sec_axis(~ . * 1, name = " ")) + 
  stat_cor(method = 'pearson', aes(x = PMMANN0, y = AG_biomass_scale, color = "aboveground biomass\n anomaly STD"), label.x = 2016, label.y = -4.0, size = 3.5)





#??????
ggplot(data = datafilter, mapping = aes(x = year, y = PMMANN0, group = 1)) + 
  geom_bar(stat = "identity", color="blue", fill="blue", width = 0.5) + 
  geom_line(mapping = aes(y = AG_biomass_scale, color="aboveground biomass anomoly"), size=1.5) + # Scale data to match desired scale
  geom_line(mapping = aes(y = Cover, color = "Cover"), size=1.5) +
  geom_line(mapping = aes(y = Salinity, color = "Salinity"), size=1.5) +
  scale_color_manual(name = "Biological Index", values = c("Cover" = "#00A9FF", "aboveground biomass anomoly" = "#F8766D", Salinity = "#00BE67"))+  
  scale_y_continuous("PMM", 
                     sec.axis = sec_axis(~ . * 1, name = " ") # Reverse transformation to match data
  )+
  stat_cor(method = 'pearson', aes(x = PMMANN0, y = AG_biomass_scale, color = "aboveground biomass anomoly"), label.x = 2016, label.y = -4.0, size = 3.5)
  +stat_cor(method = 'pearson', aes(x = PMM0, y = Cover, color="Cover"), label.x = 2016, label.y = -2.0, size = 3.5)
  +stat_cor(method = 'pearson', aes(x = PMM0, y = Salinity, color="Salinity"), label.x = 2016, label.y = -3.0, size = 3.5)



#??????
Rain <- scale(new$PP , center = TRUE, scale = TRUE)
Temperature <- scale(new$TX, center = TRUE, scale = TRUE)
Salinity <- scale(new$Salth, center = TRUE, scale = TRUE)
new_scale <- cbind(new, Rain, Temperature, Salinity)

datafilter <- filter(new_scale, year>2000, year<2022)



ggplot(data = datafilter, mapping = aes(x = year, y = PMM0, group = 1)) + 
  geom_bar(stat = "identity", color="blue", fill="blue", width = 0.5) + 
  geom_line(mapping = aes(y = Rain, color = "Rain"), size=1.5) +
  geom_line(mapping = aes(y = Temperature, color="Temperature"), size=1.5) + # Scale data to match desired scale
  geom_line(mapping = aes(y = Salinity, color = "Salinity"), size=1.5) +
  scale_color_manual(name = "Environmental Index", values = c("Rain" = "#00A9FF", "Temperature" = "#F8766D", Salinity = "#00BE67"))+  
  scale_y_continuous("PMM", 
                     sec.axis = sec_axis(~ . * 1, name = " ") # Reverse transformation to match data
  )+
  stat_cor(method = 'pearson', aes(x = PMM0, y = Temperature, color = "Temperature"), label.x = 2016, label.y = -4.0, size = 3.5)+
  stat_cor(method = 'pearson', aes(x = PMM0, y = Rain, color="Rain"), label.x = 2016, label.y = -2.0, size = 3.5)+
  stat_cor(method = 'pearson', aes(x = PMM0, y = Salinity, color="Salinity"), label.x = 2016, label.y = -3.0, size = 3.5)

