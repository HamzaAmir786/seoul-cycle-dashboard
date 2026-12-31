import streamlit as st
import matplotlib.pyplot as plt
from filters import load_data, apply_filters
import charts
from csv_explorer import uploaded_dashboard

st.set_page_config(page_title="Seoul Cycle | EDA Dashboard", page_icon="🚲",
                   layout="wide", initial_sidebar_state="expanded")

@st.cache_data
def get_data():
    return load_data()


# A new widget key resets both the displayed control and its value.
if "filter_version" not in st.session_state:
    st.session_state.filter_version = 0


def reset_filters():
    st.session_state.filter_version += 1


def widget_key(name):
    return f"{name}_{st.session_state.filter_version}"

# Keep the default dataset and allow another CSV to replace it.
if "upload_version" not in st.session_state:
    st.session_state.upload_version = 0


def remove_csv():
    st.session_state.upload_version += 1
    reset_filters()


st.sidebar.header("Dataset")
upload = st.sidebar.file_uploader(
    "Upload any CSV", type=["csv"], key=f"upload_{st.session_state.upload_version}"
)
if upload is not None:
    st.sidebar.button("Remove uploaded CSV", on_click=remove_csv, use_container_width=True)
    uploaded_dashboard(upload, widget_key, reset_filters)
    st.stop()

st.sidebar.caption("Using the original Seoul bike dataset.")

data, quality = get_data()

st.title("Seoul Cycle")
st.caption("Bike rental demand and weather • December 2017 – November 2018")
st.write("Explore when people rent bikes, how demand changes by season, and how weather relates to rental activity.")
st.caption("Hamza Aamir | SAP ID: 70182233 | Exploratory Data Analysis")

start = data["Date"].min().date()
end = data["Date"].max().date()
max_rentals = int(data["Rentals"].max())
holiday_options = sorted(data["Holiday"].unique().tolist())

st.sidebar.header("Filter all charts")
st.sidebar.button("Reset all filters", on_click=reset_filters, use_container_width=True)
dates = st.sidebar.date_input("Date range", value=(start, end), min_value=start,
                              max_value=end, key=widget_key("dates"))
season = st.sidebar.selectbox("Season", ["All seasons"] + sorted(data["Season"].unique().tolist()), key=widget_key("season"))
rentals = st.sidebar.slider("Hourly rentals", 0, max_rentals, (0, max_rentals), key=widget_key("rentals"))
holidays = st.sidebar.multiselect("Holiday status", holiday_options, default=holiday_options, key=widget_key("holidays"))
keyword = st.sidebar.text_input("Search records", placeholder="e.g. Summer or Weekend", key=widget_key("keyword"))
st.sidebar.caption("Every filter updates all KPI cards, charts and data tables.")

if len(dates) != 2:
    st.info("Select both dates to complete the date range.")
    st.stop()

filtered = apply_filters(data, dates, season, rentals, holidays, keyword)

if filtered.empty:
    st.info("No data available for the selected filters.")
    st.stop()

st.subheader("Overview")
a, b, c = st.columns(3)
d, e = st.columns(2)
a.metric("Records", f"{len(filtered):,}", f"{len(filtered)/len(data):.1%} of dataset", delta_color="off")
b.metric("Total rentals", f"{filtered['Rentals'].sum():,}")
c.metric("Average hourly", f"{filtered['Rentals'].mean():,.1f}")
d.metric("Highest hour", f"{filtered['Rentals'].max():,}")
e.metric("Lowest hour", f"{filtered['Rentals'].min():,}")

def display_chart(container, fig, caption):
    with container:
        st.pyplot(fig, use_container_width=True)
        st.caption(caption)
    plt.close(fig)

st.divider()
st.subheader("Demand over time")
left, right = st.columns(2)
display_chart(left, charts.line_chart(filtered), "Daily totals for the selected hours and dates.")
display_chart(right, charts.area_chart(filtered), "Running sum of rentals within the filtered records.")
left, right = st.columns(2)
display_chart(left, charts.pie_chart(filtered), "Proportion of selected rentals in each season.")
display_chart(right, charts.bar_chart(filtered), "Average rentals per selected hour, by season.")
display_chart(st.container(), charts.hourly_chart(filtered), "Bonus: compare average activity across the 24-hour day.")

st.divider()
st.subheader("Distribution and weather")
numeric_options = filtered.select_dtypes(include="number").columns.tolist()
metric = st.selectbox("Variable for histogram and violin plot", numeric_options,
                      index=numeric_options.index("Rentals"), key=widget_key("metric"))
scatter_options = [c for c in numeric_options if c != "Rentals"]
scatter_metric = st.selectbox("Variable for scatter plot", scatter_options,
                             index=scatter_options.index("Temperature (C)"), key=widget_key("scatter_metric"))
left, right = st.columns(2)
display_chart(left, charts.histogram(filtered, metric), "Frequency of observed values.")
display_chart(right, charts.scatter_plot(filtered, scatter_metric), "Relationship with hourly rentals; not proof of causation.")
left, right = st.columns(2)
display_chart(left, charts.box_plot(filtered), "Median, quartiles, spread and possible outliers.")
display_chart(right, charts.violin_plot(filtered, metric), "Density and distribution on holidays versus other days.")
left, right = st.columns(2)
display_chart(left, charts.heatmap(filtered), "Pearson correlation ranges from -1 to +1; blank means undefined.")
display_chart(right, charts.count_plot(filtered), "Number of selected hourly records, not total bikes.")

st.divider()
st.subheader("Explore the data")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"),
                   "filtered_seoul_bike_data.csv", "text/csv")

with st.expander("Data cleaning and dataset information"):
    st.write(quality)
    st.write("Original CSV is kept unchanged. Headers and dates are normalized, blank cells and duplicates are checked, and invalid essential values are removed. Zero rentals are valid, including periods when the service was closed.")
    st.markdown("Source: [UCI Seoul Bike Sharing Demand](https://archive.ics.uci.edu/dataset/560/seoul+bike+sharing+demand) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)")
