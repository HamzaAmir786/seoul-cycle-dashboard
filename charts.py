import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BLUE = "#157A8A"
NAVY = "#163A57"
GOLD = "#D99438"
PALETTE = [BLUE, GOLD, "#4D8B65", "#8197B0"]
SEASONS = ["Winter", "Spring", "Summer", "Autumn"]

sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=0.95)


def new_chart(title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(7.5, 4.1), layout="constrained")
    ax.set_title(title, loc="left", fontweight="bold", color=NAVY, pad=12)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    return fig, ax


def pie_chart(data):
    fig, ax = new_chart("Share of rentals by season")
    totals = data.groupby("Season")["Rentals"].sum().reindex(SEASONS).dropna()
    totals = totals[totals > 0]
    if totals.empty:
        ax.text(.5, .5, "No rentals in selected records", ha="center", va="center")
        ax.set_axis_off()
    else:
        ax.pie(totals, labels=totals.index, autopct="%1.1f%%",
               colors=[PALETTE[SEASONS.index(s)] for s in totals.index],
               startangle=90, wedgeprops={"edgecolor": "white"})
    return fig


def histogram(data, metric="Rentals"):
    fig, ax = new_chart(f"Distribution of {metric}", metric, "Number of records")
    sns.histplot(data=data, x=metric, bins=25, color=BLUE, ax=ax)
    return fig


def line_chart(data):
    fig, ax = new_chart("Daily total bike rentals", "Date", "Rentals per day")
    daily = data.groupby("Date")["Rentals"].sum()
    ax.plot(daily.index, daily.values, color=BLUE, linewidth=1.7, marker="." if len(daily) < 10 else None)
    fig.autofmt_xdate(rotation=25)
    return fig


def bar_chart(data):
    fig, ax = new_chart("Average hourly rentals by season", "Season", "Mean hourly rentals")
    mean = data.groupby("Season")["Rentals"].mean().reindex(SEASONS).dropna()
    ax.bar(mean.index, mean.values, color=[PALETTE[SEASONS.index(s)] for s in mean.index])
    return fig


def scatter_plot(data, metric="Temperature (C)"):
    fig, ax = new_chart(f"{metric} vs rentals", metric, "Hourly rentals")
    sns.scatterplot(data=data, x=metric, y="Rentals", color=BLUE,
                    alpha=.32, s=16, linewidth=0, ax=ax)
    return fig


def box_plot(data):
    fig, ax = new_chart("Hourly rental spread by season", "Season", "Hourly rentals")
    order = [s for s in SEASONS if s in data["Season"].unique()]
    sns.boxplot(data=data, x="Season", y="Rentals", order=order, color=BLUE, ax=ax)
    return fig


def heatmap(data):
    fig, ax = new_chart("Correlation between numerical variables")
    # Constant columns give undefined correlation and are omitted.
    numeric = data.select_dtypes(include="number")
    numeric = numeric.loc[:, numeric.nunique() > 1]
    if len(numeric.columns) < 2:
        ax.text(.5, .5, "Not enough varying values for correlation", ha="center", va="center")
        ax.set_axis_off()
    else:
        sns.heatmap(numeric.corr(), cmap="vlag", vmin=-1, vmax=1, center=0,
                    annot=len(numeric.columns) <= 12, fmt=".1f", annot_kws={"size": 7},
                    linewidths=.25, ax=ax, cbar_kws={"label": "Pearson r"})
        ax.tick_params(axis="both", labelsize=7)
    return fig


def area_chart(data):
    fig, ax = new_chart("Cumulative bike rentals", "Date", "Running total of rentals")
    cumulative = data.groupby("Date")["Rentals"].sum().cumsum()
    ax.fill_between(cumulative.index, cumulative.values, color=BLUE, alpha=.28)
    ax.plot(cumulative.index, cumulative.values, color=BLUE, linewidth=1.6,
            marker="." if len(cumulative) < 10 else None)
    ax.ticklabel_format(axis="y", style="plain")
    fig.autofmt_xdate(rotation=25)
    return fig


def count_plot(data):
    fig, ax = new_chart("Number of hourly records by day type", "Day type", "Records")
    sns.countplot(data=data, x="Day type", color=BLUE, ax=ax)
    return fig


def violin_plot(data, metric="Rentals"):
    fig, ax = new_chart(f"{metric} distribution by holiday", "Holiday status", metric)
    # KDE cannot estimate density for a group containing only one distinct value.
    order = list(data["Holiday"].unique())
    sns.violinplot(data=data, x="Holiday", y=metric, order=order, color=BLUE,
                   cut=0, inner="quartile", ax=ax)
    # Show single-value observations too.
    single = data.groupby("Holiday")[metric].transform("nunique") <= 1
    if single.any():
        sns.stripplot(data=data.loc[single].drop_duplicates(["Holiday", metric]),
                      x="Holiday", y=metric, order=order,
                      color=NAVY, size=5, jitter=False, ax=ax)
    return fig


def hourly_chart(data):
    fig, ax = new_chart("Average rentals by hour", "Hour of day", "Mean hourly rentals")
    hourly = data.groupby("Hour")["Rentals"].mean()
    ax.bar(hourly.index, hourly.values, color=BLUE)
    ax.set_xticks(range(0, 24, 3))
    return fig

