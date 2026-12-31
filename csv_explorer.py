"""Upload, clean, filter and visualize CSV files with different columns."""
from io import StringIO
import csv
import hashlib
import re

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from charts import new_chart, BLUE, NAVY, PALETTE


@st.cache_data(show_spinner=False)
def read_uploaded_csv(raw):
    """Read common CSV encodings and separators without changing the source."""
    if not raw:
        return pd.DataFrame(), "No data available."
    encodings = ["utf-16", "utf-8-sig", "cp1252", "latin-1"] if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else ["utf-8-sig", "cp1252", "latin-1"]
    text = None
    for encoding in encodings:
        try:
            text = raw.decode(encoding)
            break
        except UnicodeError:
            continue
    if text is None or not text.strip() or "\x00" in text:
        return pd.DataFrame(), "No readable CSV data available."

    try:
        separator = csv.Sniffer().sniff(text[:32768], delimiters=",;\t|").delimiter
    except csv.Error:
        separator = ","

    note = ""
    try:
        frame = pd.read_csv(StringIO(text), sep=separator, dtype=str)
    except (pd.errors.ParserError, ValueError):
        try:
            frame = pd.read_csv(StringIO(text), sep=separator, dtype=str,
                                on_bad_lines="skip", engine="python")
            note = "Some malformed rows were skipped."
        except (pd.errors.ParserError, ValueError):
            return pd.DataFrame(), "No readable CSV data available."

    frame.columns = [str(column).strip() or f"Column {i+1}"
                     for i, column in enumerate(frame.columns)]
    # Avoid duplicate names after trimming; keep every column.
    used = set()
    names = []
    for name in frame.columns:
        unique = name
        number = 2
        while unique in used:
            unique = f"{name} ({number})"
            number += 1
        names.append(unique)
        used.add(unique)
    frame.columns = names

    for column in frame.columns:
        values = frame[column].astype("string").str.strip().replace("", pd.NA)
        present = values.dropna()
        if present.empty:
            frame[column] = values
            continue

        # Look for dates before testing numbers. Do not treat ordinary IDs as dates.
        date_like = present.str.contains(r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}", regex=True).mean()
        date_named = bool(re.search(r"date|timestamp|datetime", column, re.I))
        if date_like >= 0.8 or date_named:
            # Infer day-first notation when an unambiguous day exceeds 12.
            parts = present.str.extract(r"^(\d{1,2})[-/](\d{1,2})[-/]\d{2,4}$")
            first = pd.to_numeric(parts[0], errors="coerce")
            second = pd.to_numeric(parts[1], errors="coerce")
            day_first = bool((first > 12).any() and not (second > 12).any())
            parsed = pd.to_datetime(values, format="mixed", errors="coerce",
                                    dayfirst=day_first, utc=True)
            if parsed.notna().sum() / len(present) >= 0.8:
                frame[column] = parsed.dt.tz_convert(None)
                continue

        # Commas in valid thousands-formatted numbers can be removed.
        cleaned = values.str.replace(r"(?<=\d),(?=\d{3}(?:\D|$))", "", regex=True)
        numeric = pd.to_numeric(cleaned, errors="coerce").replace([np.inf, -np.inf], np.nan)
        if numeric.notna().sum() / len(present) >= 0.9:
            frame[column] = numeric.astype(float)
        else:
            frame[column] = values
    frame = frame.dropna(how="all").reset_index(drop=True)
    return frame, note


def column_types(frame):
    numbers = [c for c in frame.select_dtypes(include="number").columns
               if frame[c].notna().any()]
    dates = [c for c in frame.select_dtypes(include="datetime").columns
             if frame[c].notna().any()]
    categories = [c for c in frame.columns if c not in numbers + dates
                  and 1 <= frame[c].nunique() <= 500]
    return numbers, dates, categories


def search_rows(frame, text):
    if not text.strip():
        return frame
    matches = pd.Series(False, index=frame.index)
    for name in frame:
        matches |= frame[name].astype(str).str.contains(text.strip(), case=False,
                                                      regex=False, na=False)
    return frame.loc[matches]


def make_charts(frame, numeric, category, date, second):
    """Return figures only when the filtered columns support them."""
    figures = []

    def add(title, xlabel, ylabel, draw):
        fig, ax = new_chart(title, xlabel, ylabel)
        try:
            draw(ax)
            figures.append(fig)
        except (ValueError, TypeError, IndexError, np.linalg.LinAlgError, OverflowError):
            plt.close(fig)

    if category:
        counts = frame[category].dropna().astype(str).value_counts().head(10)
        if not counts.empty:
            add(f"Count by {category}", category, "Records",
                lambda ax: (ax.bar(counts.index, counts.values, color=BLUE),
                            ax.tick_params(axis="x", rotation=30)))
            if len(counts) >= 2:
                all_counts = frame[category].dropna().astype(str).value_counts()
                if len(all_counts) > 7:
                    top = all_counts.head(7)
                    other_label = "Other categories"
                    while other_label in top.index:
                        other_label += " (remaining)"
                    all_counts = pd.concat([top, pd.Series({other_label: all_counts.iloc[7:].sum()})])
                add(f"Share by {category}", "", "",
                    lambda ax: ax.pie(all_counts.values, labels=all_counts.index,
                                      autopct="%1.1f%%", colors=PALETTE, startangle=90))

    if numeric:
        values = frame[numeric].dropna()
        if len(values) >= 2:
            add(f"Distribution of {numeric}", numeric, "Records",
                lambda ax: ax.hist(values, bins=25, color=BLUE))
            add(f"Box plot of {numeric}", numeric, "",
                lambda ax: ax.boxplot(values, vert=False, patch_artist=True,
                                      boxprops={"facecolor": BLUE, "alpha": .6}))
        if len(values) >= 3 and values.nunique() > 1:
            add(f"Violin plot of {numeric}", numeric, "",
                lambda ax: sns.violinplot(x=values, color=BLUE, cut=0, ax=ax))

    if numeric and category:
        grouped = frame[[category, numeric]].dropna()
        if not grouped.empty:
            leading = grouped[category].value_counts().head(10).index
            means = grouped[grouped[category].isin(leading)].groupby(category)[numeric].mean()
            if len(means) >= 2:
                add(f"Mean {numeric} by {category}", category, f"Mean {numeric}",
                    lambda ax: (ax.bar(means.index.astype(str), means.values, color=BLUE),
                                ax.tick_params(axis="x", rotation=30)))

    if numeric and second and numeric != second:
        pairs = frame[[second, numeric]].dropna()
        if len(pairs) >= 2:
            if len(pairs) > 5000:
                pairs = pairs.sample(5000, random_state=42)
            add(f"{second} vs {numeric}", second, numeric,
                lambda ax: ax.scatter(pairs[second], pairs[numeric], s=14, color=BLUE, alpha=.45))

    numeric_frame = frame.select_dtypes(include="number")
    varying = [c for c in numeric_frame if numeric_frame[c].nunique() > 1][:12]
    if len(varying) >= 2:
        corr = numeric_frame[varying].corr()
        if corr.notna().sum().sum() > len(varying):
            add("Correlation heatmap", "", "",
                lambda ax: sns.heatmap(corr, vmin=-1, vmax=1, cmap="vlag",
                                       annot=len(varying) <= 8, fmt=".2f", ax=ax))

    if date:
        if numeric:
            timeline = frame[[date, numeric]].dropna().groupby(date)[numeric].mean().sort_index()
            label = f"Mean {numeric}"
        else:
            timeline = frame[date].dropna().value_counts().sort_index()
            label = "Records"
        # Reduce extremely dense date axes to daily values.
        if isinstance(timeline.index, pd.DatetimeIndex) and len(timeline) > 1000:
            timeline = timeline.resample("D").mean().dropna() if numeric else timeline.resample("D").sum()
        if len(timeline) >= 2:
            add(f"{label} over time", date, label,
                lambda ax: (ax.plot(timeline.index, timeline.values, color=BLUE),
                            ax.tick_params(axis="x", rotation=25)))
            add(f"Cumulative {label.lower()}", date, f"Cumulative {label.lower()}",
                lambda ax: (ax.fill_between(timeline.index, timeline.cumsum().values, color=BLUE, alpha=.3),
                            ax.plot(timeline.index, timeline.cumsum().values, color=BLUE),
                            ax.tick_params(axis="x", rotation=25)))

    return figures


def uploaded_dashboard(upload, key_function, reset_filters):
    st.title("CSV Explorer")
    st.caption("Hamza Aamir | SAP ID: 70182233 | Exploratory Data Analysis")
    st.write(f"Dataset: {upload.name}")
    raw = upload.getvalue()
    if len(raw) > 50 * 1024 * 1024:
        st.info("No data displayed. Please upload a CSV smaller than 50 MB.")
        return

    frame, note = read_uploaded_csv(raw)
    if frame.empty:
        st.info(note or "No data available in this file.")
        return
    if note:
        st.caption(note)

    # A different file receives its own filter state.
    fingerprint = hashlib.sha256(raw).hexdigest()[:10]
    def key(name):
        return key_function("csv_" + fingerprint + "_" + name)

    nums, dates, cats = column_types(frame)
    st.sidebar.header("Filter all charts")
    st.sidebar.button("Reset all filters", on_click=reset_filters, key=key("reset"),
                      use_container_width=True)
    filtered = frame.copy()

    date_col = None
    if dates:
        date_col = st.sidebar.selectbox("Date column", dates, key=key("date_col"))
        date_values = frame[date_col].dropna()
        low = date_values.min().date()
        high = date_values.max().date()
        date_range = st.sidebar.date_input("Date range", value=(low, high),
                                          min_value=low, max_value=high,
                                          key=key("date_range_" + date_col))
        if len(date_range) == 2:
            start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
            if tuple(date_range) != (low, high):
                filtered = filtered[filtered[date_col].dt.normalize().between(start, end)]
        else:
            st.info("Select both dates to complete the range.")
            return

    cat_col = None
    if cats:
        cat_col = st.sidebar.selectbox("Category column", cats, key=key("cat_col"))
        choices = sorted(frame[cat_col].dropna().astype(str).unique().tolist())
        selected = st.sidebar.multiselect("Category values (empty = all)", choices,
                                          key=key("categories_" + cat_col))
        if selected:
            filtered = filtered[filtered[cat_col].astype(str).isin(selected)]

    num_col = None
    if nums:
        num_col = st.sidebar.selectbox("Numeric column", nums, key=key("num_col"))
        low, high = float(frame[num_col].min()), float(frame[num_col].max())
        if np.isfinite(low) and np.isfinite(high) and low < high and max(abs(low), abs(high)) < 1e15:
            num_range = st.sidebar.slider("Numeric range", low, high, (low, high),
                                           key=key("range_" + num_col))
            if tuple(num_range) != (low, high):
                filtered = filtered[filtered[num_col].between(*num_range)]
        else:
            st.sidebar.caption("A range slider is not available for this column.")

    text = st.sidebar.text_input("Search records", key=key("search"))
    filtered = search_rows(filtered, text)
    if filtered.empty:
        st.info("No data available for the selected filters.")
        return

    st.subheader("Overview")
    a, b, c = st.columns(3)
    a.metric("Records", f"{len(filtered):,}")
    b.metric("Columns", f"{len(filtered.columns):,}")
    c.metric("Missing cells", f"{filtered.isna().sum().sum():,}")
    if num_col and filtered[num_col].notna().any():
        stats = filtered[num_col].dropna()
        a, b, c = st.columns(3)
        a.metric(f"Average {num_col}", f"{stats.mean():,.2f}")
        b.metric(f"Highest {num_col}", f"{stats.max():,.2f}")
        c.metric(f"Lowest {num_col}", f"{stats.min():,.2f}")

    second = None
    if num_col and len(nums) >= 2:
        second = st.selectbox("Compare with", [n for n in nums if n != num_col],
                              key=key("second_" + num_col))

    st.subheader("Charts")
    figures = make_charts(filtered, num_col, cat_col, date_col, second)
    if not figures:
        st.info("No suitable charts are available for these columns.")
    else:
        for index in range(0, len(figures), 2):
            columns = st.columns(2)
            for col, fig in zip(columns, figures[index:index+2]):
                with col:
                    st.pyplot(fig, use_container_width=True)
                plt.close(fig)

    st.subheader("Explore the data")
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                       "filtered_data.csv", "text/csv", key=key("download"))
    with st.expander("Data information"):
        st.write(f"Original records: {len(frame):,}")
        st.write(f"Numeric columns: {', '.join(nums) or 'None'}")
        st.write(f"Date columns: {', '.join(dates) or 'None'}")
        st.write(f"Category columns: {', '.join(cats) or 'None'}")
        st.caption("Column types are inferred from the values. Missing data is preserved where possible; charts use available values.")
