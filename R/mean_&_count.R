# mean_&_count.R - LEGACY descriptive means & sample counts per site/season (Table 1); references original files not shipped.
rm(list=ls())
library(dplyr)
library(ggplot2)
library(ggpubr)
library(readxl)

#classifyandmerge

data <- read_excel("data/byseason1.xlsx", sheet = '0121')
summary_data <- data %>%
  group_by(year) %>%
  summarise(covermeanvalue = mean(cover, na.rm = TRUE))

count <- read_excel("data/withoutw.xlsx")
summary_count <- count %>%
  group_by(year) %>%
  summarise(coverhighestvalue = max(cover, na.rm = TRUE), 
            coverlowestvalue = min(cover, na.rm = TRUE),
            samplethisnumber = sum(!is.na(cover)))
summary_count$coverhighestvalue[is.infinite(summary_count$coverhighestvalue)] <- NaN
summary_count$coverlowestvalue[is.infinite(summary_count$coverlowestvalue)] <- NaN

summary<- inner_join(summary_data, summary_count, by = "year") 


# create ggplot object
p <- ggplot(summary, aes(x = year, y = covermeanvalue)) +
  geom_line(aes(group = 1), color = "black") +   # line (black)
  geom_ribbon(aes(ymin = coverlowestvalue, ymax = coverhighestvalue), fill = "blue", alpha = 0.5)  # fill the region between min and max values in blue

# add a right-hand axis for the histogram
p <- p + geom_bar(aes(y = samplethisnumber), stat = "identity", fill = "orange", alpha = 0.7) + 
  scale_y_continuous(sec.axis = sec_axis(trans = ~. - 5, name = "sample count", breaks = seq(0, 50, by = 10), labels = seq(0, 50, by = 10)),
                     breaks = seq(0, 100, by = 10), limits = c(0, 100))

# add labels
p <- p + labs(title = "Annual mean, max, min and sample count", x = "Year", y = "Value")

# print the figure
print(p)