# Seoul Cycle - Bike Rental Dashboard

**Student:** Hamza Aamir  
**SAP ID:** 70182233  
**Course:** Exploratory Data Analysis  
**Instructor:** Ali Hassan Sherazi  
**Submission date:** 31 December 2026

## 1. Project overview

Seoul Cycle is a Python dashboard that explores hourly bicycle rentals in Seoul, South Korea. It helps the viewer understand demand by date, hour, season, holiday status and weather. The dashboard is built with Streamlit, Pandas, NumPy, Matplotlib and Seaborn.

### Questions
- Which season has the highest average bike rental demand?
- At which hour are bikes rented most often?
- Do holidays and weather conditions relate to rental demand?
- How do daily and cumulative rentals change over the year?

## 2. Dataset

- Name: Seoul Bike Sharing Demand
- Source: UCI Machine Learning Repository
- Dataset page: https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand
- DOI: https://doi.org/10.24432/C5F62R
- Creator: Sathishkumar Veerappampalayam Easwaramoorthy (2020)
- License: Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/
- Original file: data/SeoulBikeData.csv
- 8,760 rows, 14 original columns, 1 December 2017 to 30 November 2018
- Numerical fields: rentals, hour, temperature, humidity, wind, visibility, dew point, sunlight, rainfall and snowfall.
- Categorical fields: season, holiday and functioning day.

The source CSV is included unchanged. No credentials or network access are needed to load it.

## 3. Data cleaning

The original CSV uses a non-UTF-8 character in its temperature headers and dates stored as DD/MM/YYYY text. Pandas reads the file using the appropriate encoding, simplifies headers, strips unnecessary spaces, converts dates and numbers to suitable types, checks empty values and duplicates, rejects invalid essential records and sorts the time series. It creates Timestamp, Weekday and Day type for analysis.

The original file contains zero blank cells and zero exact duplicate rows. No missing entries or duplicates are invented. Zero rental counts are valid, including hours when service was closed. All 8,760 source records are retained by the intended cleaning rules.

## 4. Requirements

Install Python 3.11 or 3.12 from https://www.python.org/downloads/ if it is not installed. Open a terminal in the extracted dashboard_project folder.

Windows:
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

macOS/Linux:
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Open the Local URL shown in the terminal (normally http://localhost:8501). To stop the app, press Ctrl+C.

For the EDA notebook, install Jupyter separately:
```powershell
.\.venv\Scripts\python.exe -m pip install jupyter
.\.venv\Scripts\python.exe -m jupyter notebook
```
Open notebooks/analysis.ipynb and select Run All.

## 5. Dashboard

The top cards show record count, total rentals, average rentals per hour, highest hourly rentals and lowest hourly rentals. All use the same filtered dataset.

| Required chart | Purpose |
|---|---|
| Pie | Share of rentals by season |
| Histogram | Distribution of a chosen numerical variable |
| Line | Daily total rentals |
| Bar | Average hourly rentals per season |
| Scatter | Relationship between selected numerical variable and rentals |
| Box | Median, quartiles and outliers by season |
| Heatmap | Pearson correlation of numerical features |
| Area | Cumulative rentals over selected dates |
| Count | Number of hourly records by weekday/weekend |
| Violin | Distribution of the selected metric by holiday status |
| Bonus hourly bar | Average rentals by hour of day |

Filters: date range, season dropdown, rental count slider, holiday multi-select, literal search across columns and reset button. Filters apply together to all charts, cards and the table. Empty results show a clear message. Numerical chart controls allow additional numeric columns to be explored if they are added to the CSV, provided the original required columns are retained.

### Upload your own CSV

The default dashboard uses the original Seoul dataset. Upload a different CSV using the sidebar. The CSV Explorer detects date, numerical and categorical columns from the available values. It automatically shows charts suited to those columns and skips charts that cannot be created. Choose available columns to filter or compare, and use Reset all filters to return to default selections. Empty files and empty results show an information message rather than a chart error. Remove uploaded CSV returns to the original Seoul dashboard. Comma, semicolon, tab and pipe separators and common text encodings are supported; files must be readable CSVs under 50 MB. Column types are inferred, so unusual formats may need correction in the source file.

## 6. Main findings

Calculated from the entire original dataset:

- Total rentals: 6,172,314. Hourly mean: 704.60.
- Highest recorded hourly count: 3,556. Lowest: 0.
- Summer has the highest average hourly count (1,034.07); Winter has the lowest (225.54).
- The highest average hourly demand occurs at 18:00, at approximately 1,502.93 bikes per hourly record.
- Average hourly rentals on holidays are 499.76, compared with 715.23 on non-holidays.
- There are 295 closed-service hourly records and 8,465 open-service hourly records.

These are descriptive observations, not evidence that weather or holidays directly cause changes in demand.

## 7. Folder structure

```
dashboard_project/
  data/SeoulBikeData.csv
  notebooks/analysis.ipynb
  app.py
  charts.py
  csv_explorer.py
  filters.py
  requirements.txt
  README.md
  DEMO_GUIDE.md
  DEPLOYMENT.md
  smoke_test.py
  .streamlit/config.toml
  .gitignore
```

## 8. Test and deployment

After installing dependencies, run:
```powershell
.\.venv\Scripts\python.exe smoke_test.py
```

The smoke test verifies the dataset, filtering logic and chart generation for normal and small selections. Then launch the dashboard and verify that filters and reset affect all charts.

See DEPLOYMENT.md for GitHub and Streamlit Community Cloud instructions. DEMO_GUIDE.md contains a 6-7 minute presentation outline.
