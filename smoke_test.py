"""Run after installing requirements: python smoke_test.py"""
import matplotlib.pyplot as plt
from filters import load_data, apply_filters
import charts

df, quality = load_data()
assert len(df) == 8760
assert quality["Original columns"] == 14
assert quality["Duplicate rows removed"] == 0
assert quality["Original missing cells"] == 0
assert df["Rentals"].sum() == 6172314
assert df["Date"].min().strftime("%Y-%m-%d") == "2017-12-01"
assert df["Date"].max().strftime("%Y-%m-%d") == "2018-11-30"

dates = (df["Date"].min(), df["Date"].max())
limits = (0, int(df["Rentals"].max()))
holidays = ["Holiday", "No Holiday"]
all_rows = apply_filters(df, dates, "All seasons", limits, holidays, "")
assert len(all_rows) == len(df)
summer = apply_filters(df, dates, "Summer", limits, holidays, "")
assert len(summer) > 0 and summer["Season"].eq("Summer").all()
narrow = apply_filters(df, (dates[0], dates[0]), "All seasons", (0, 500), holidays, "")
assert len(narrow) > 0 and narrow["Date"].eq(dates[0]).all()
assert narrow["Rentals"].le(500).all()
holiday = apply_filters(df, dates, "All seasons", limits, ["Holiday"], "")
assert len(holiday) > 0 and holiday["Holiday"].eq("Holiday").all()
weekend = apply_filters(df, dates, "All seasons", limits, holidays, "Weekend")
assert len(weekend) > 0 and weekend["Day type"].eq("Weekend").all()
assert apply_filters(df, dates, "All seasons", limits, [], "").empty
assert apply_filters(df, dates, "All seasons", limits, holidays, "no-such-value").empty

plots = [charts.pie_chart, charts.histogram, charts.line_chart,
         charts.bar_chart, charts.scatter_plot, charts.box_plot,
         charts.heatmap, charts.area_chart, charts.count_plot,
         charts.violin_plot, charts.hourly_chart]
for sample in [df, summer, df.iloc[:1], df[df["Rentals"] == 0]]:
    for plot in plots:
        fig = plot(sample)
        fig.canvas.draw()
        plt.close(fig)
        print("PASS", plot.__name__, "-", len(sample), "records")

print("All checks passed.")
