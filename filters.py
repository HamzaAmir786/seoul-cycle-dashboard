from pathlib import Path
import pandas as pd
import numpy as np

DATA_FILE = Path(__file__).parent / "data" / "SeoulBikeData.csv"


def load_data(path=DATA_FILE):
    # The original CSV uses a non-UTF-8 degree symbol in its headers.
    raw = pd.read_csv(path, encoding="cp1252")
    data = raw.copy()
    before = len(data)

    # Use short, readable names. Extra columns are preserved.
    names = {
        "Rented Bike Count": "Rentals",
        "Temperature(°C)": "Temperature (C)",
        "Humidity(%)": "Humidity (%)",
        "Wind speed (m/s)": "Wind speed (m/s)",
        "Visibility (10m)": "Visibility (10m)",
        "Dew point temperature(°C)": "Dew point (C)",
        "Solar Radiation (MJ/m2)": "Solar radiation (MJ/m2)",
        "Rainfall(mm)": "Rainfall (mm)",
        "Snowfall (cm)": "Snowfall (cm)",
        "Seasons": "Season",
        "Functioning Day": "Service open"
    }
    # Normalize any damaged degree character in the two relevant headers.
    data.columns = [c.strip() for c in data.columns]
    for column in data.columns:
        if column.startswith("Temperature("):
            names[column] = "Temperature (C)"
        elif column.startswith("Dew point temperature("):
            names[column] = "Dew point (C)"
    data = data.rename(columns=names)

    # Clean whitespace, empty strings, duplicates and incorrect types.
    for column in data.select_dtypes(include=["object", "string"]).columns:
        data[column] = data[column].str.strip().replace("", np.nan)
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().copy()
    data["Date"] = pd.to_datetime(data["Date"], format="%d/%m/%Y", errors="coerce")
    numeric = ["Rentals", "Hour", "Temperature (C)", "Humidity (%)",
               "Wind speed (m/s)", "Visibility (10m)", "Dew point (C)",
               "Solar radiation (MJ/m2)", "Rainfall (mm)", "Snowfall (cm)"]
    for column in numeric:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    # Keep valid readings; do not impute invented rental counts.
    data = data.dropna(subset=["Date", "Hour", "Rentals", "Season",
                               "Holiday", "Service open"])
    valid = (data["Hour"].between(0, 23) & (data["Rentals"] >= 0))
    data = data.loc[valid].copy()
    data["Hour"] = data["Hour"].astype(int)
    data["Timestamp"] = data["Date"] + pd.to_timedelta(data["Hour"], unit="h")
    data["Weekday"] = data["Date"].dt.day_name()
    data["Day type"] = np.where(data["Date"].dt.dayofweek >= 5, "Weekend", "Weekday")
    data = data.sort_values("Timestamp").reset_index(drop=True)
    quality = {
        "Original rows": before,
        "Original columns": len(raw.columns),
        "Original missing cells": int(raw.isna().sum().sum()),
        "Duplicate rows removed": duplicates,
        "Clean rows": len(data),
        "Other rows rejected": before - duplicates - len(data),
        "Remaining missing cells": int(data.isna().sum().sum())
    }
    return data, quality


def apply_filters(data, dates, season, rental_range, holidays, keyword):
    start, end = pd.Timestamp(dates[0]), pd.Timestamp(dates[1])
    result = data.loc[
        data["Date"].between(start, end)
        & data["Rentals"].between(*rental_range)
        & data["Holiday"].isin(holidays)
    ].copy()
    if season != "All seasons":
        result = result[result["Season"] == season]
    if keyword.strip():
        # Literal, case-insensitive search across the displayed columns.
        query = keyword.strip()
        found = pd.Series(False, index=result.index)
        for column in result.columns:
            found |= result[column].astype(str).str.contains(
                query, case=False, regex=False, na=False
            )
        result = result[found]
    return result
