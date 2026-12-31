# Dashboard demo - 6 to 7 minutes

## 0:00-0:40 - Introduction
Assalam-o-Alaikum. My name is Hamza Aamir, and my SAP ID is 70182233. My project is Seoul Cycle, a bike rental dashboard. The aim is to understand how bike rental demand changes with time, season, holidays and weather.

## 0:40-1:20 - Dataset
I used an open dataset from the UCI Machine Learning Repository. It has 8,760 hourly records and 14 columns. The data covers one year. It contains bike rentals, temperature, humidity, rainfall, snowfall, season and holiday information.

## 1:20-2:10 - Cleaning and code
Open filters.py. Explain that Pandas loads the original file, fixes column headers, checks missing values and duplicates, converts the date to a proper date type, and creates useful columns. The original file has no blank cells or exact duplicate rows, so I do not remove valid zero-rental records. Show the EDA notebook and its summary.
The charts.py file contains the chart functions, while app.py connects the charts, sidebar and KPIs with Streamlit.

## 2:10-3:40 - Time and seasonal charts
Open the dashboard. The overview cards show the main statistics. The line chart shows daily totals, while the area chart shows total rentals increasing with time. The pie chart shows each season's share, and the bar chart compares average hourly demand. Summer has the highest average, around 1,034 bikes per hour. The extra hourly chart shows the highest average demand around 6 PM.

## 3:40-4:45 - Other charts
The histogram shows how often different values occur. The scatter plot shows the relationship between rentals and temperature. The box plot shows the median and spread. The violin plot shows the density of values. The heatmap displays correlations, and the count plot compares the number of weekday and weekend records.

## 4:45-5:50 - Filters
Choose Summer from the season dropdown. Point out that every chart and KPI changes. Select part of the date range and then change the rental range. Choose Holiday in the multiselect. Try the text search with Summer or Weekend. Show the filtered table and click Reset all filters to return to the original dashboard.

## 5:50-6:30 - Conclusion
The dataset contains more than six million rentals in total. The dashboard helps people compare periods and see which conditions are linked with higher or lower demand. The project uses Python, Pandas, NumPy, Matplotlib, Seaborn and Streamlit. Thank you.
