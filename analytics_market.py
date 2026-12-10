"""Overview and price views for the automobile dashboard."""

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import pandas as pd
import seaborn as sns
import streamlit as st

from dashboard_ui import (
    COLORS,
    category_colors,
    chart_header,
    display_figure,
    insight,
    page_intro,
    style_axis,
)


def _price_axis(ax) -> None:
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"${value / 1000:,.0f}k"))


def _category_label(value) -> str:
    value = str(value)
    brand_names = {"bmw": "BMW", "mercedes-benz": "Mercedes-Benz", "alfa-romero": "Alfa Romeo", "peugot": "Peugeot"}
    if value in brand_names:
        return brand_names[value]
    if value in {"fwd", "rwd", "4wd", "dohc", "dohcv", "ohc", "ohcf", "ohcv"}:
        return value.upper()
    return value.replace("-", " ").title()


def _feature_label(feature: str) -> str:
    units = {
        "Horsepower": "hp",
        "Engine Size": "cu in",
        "Curb Weight": "lb",
        "City MPG": "mpg",
        "Highway MPG": "mpg",
        "Peak RPM": "rpm",
        "Wheelbase": "in",
        "Length": "in",
        "Width": "in",
        "Height": "in",
        "Bore": "in",
        "Stroke": "in",
    }
    return f"{feature} ({units[feature]})" if feature in units else feature


def render_overview(df: pd.DataFrame) -> None:
    page_intro(
        "DATASET OVERVIEW",
        "The automobile landscape",
        "A closer look at the vehicles, brands and powertrains behind the data.",
    )
    metrics = st.columns(4)
    metrics[0].metric("Vehicles", f"{len(df):,}", help="Vehicles with a recorded price.")
    metrics[1].metric("Median price", f"${df['Price'].median():,.0f}")
    metrics[2].metric("Median horsepower", f"{df['Horsepower'].median():,.0f} hp")
    metrics[3].metric("Average city mileage", f"{df['City MPG'].mean():.1f} mpg")

    company_counts = df["Company"].value_counts()
    body_counts = df["Body Style"].value_counts()
    insight(
        f"{df['Company'].nunique()} brands are represented. "
        f"{_category_label(company_counts.index[0])} has the most vehicles "
        f"({company_counts.iloc[0]}), while {_category_label(body_counts.index[0]).lower()} "
        f"is the most common body style ({body_counts.iloc[0] / len(df):.0%} of the dataset).",
        label="THE BIG PICTURE",
    )

    left, right = st.columns(2)
    with left, st.container(border=True, key="chart-brands"):
        chart_header("Brands in the dataset", "The 15 most represented manufacturers, ranked by vehicle count.")
        counts = company_counts.head(15).sort_values()
        fig, ax = plt.subplots(figsize=(8, 5.6))
        colors = [COLORS["cyan"] if value == counts.max() else COLORS["blue"] for value in counts]
        bars = ax.barh([_category_label(label) for label in counts.index], counts.values,
                       height=0.62, color=colors, alpha=0.9)
        style_axis(ax, grid="x")
        ax.bar_label(bars, padding=6, color=COLORS["text"], fontsize=11)
        ax.set(xlabel="Vehicles", ylabel="", xlim=(0, counts.max() * 1.18))
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
        display_figure(fig)

    with right, st.container(border=True, key="chart-body-styles"):
        chart_header("Body styles", "How the collection is split across five vehicle shapes.")
        counts = body_counts.sort_values()
        fig, ax = plt.subplots(figsize=(8, 5.6))
        bars = ax.barh([_category_label(label) for label in counts.index], counts.values,
                       height=0.52, color=category_colors("Body Style", counts.index), alpha=0.95)
        style_axis(ax, grid="x")
        ax.bar_label(bars, labels=[f"{value}  ·  {value / len(df):.0%}" for value in counts],
                     padding=7, color=COLORS["text"], fontsize=11)
        ax.set(xlabel="Vehicles", ylabel="", xlim=(0, counts.max() * 1.33))
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
        display_figure(fig)

    chart_header("Under the hood", "Fuel, drive layout and engine architecture across the same vehicles.")
    columns = st.columns(3)
    for column, feature, title in zip(
        columns,
        ["Fuel Type", "Drive Wheels", "Engine Type"],
        ["Fuel type", "Drive wheels", "Engine type"],
    ):
        with column, st.container(border=True, key=f"chart-powertrain-{feature}"):
            chart_header(title)
            counts = df[feature].value_counts()
            fig, ax = plt.subplots(figsize=(5.8, 5.1))
            wedges, _ = ax.pie(
                counts.values,
                startangle=90,
                counterclock=False,
                colors=category_colors(feature, counts.index),
                wedgeprops={"width": 0.23, "edgecolor": COLORS["panel"], "linewidth": 3},
            )
            ax.text(0, 0.08, f"{counts.iloc[0] / counts.sum():.0%}", ha="center", va="center",
                    fontsize=28, fontweight="bold", color=COLORS["text"])
            ax.text(0, -0.18, _category_label(counts.index[0]), ha="center", va="center",
                    fontsize=12, color=COLORS["muted"])
            labels = [f"{_category_label(label)}   {value} ({value / counts.sum():.0%})"
                      for label, value in counts.items()]
            ax.legend(wedges, labels, loc="upper center", bbox_to_anchor=(0.5, -0.02),
                      ncol=2 if len(counts) > 3 else 1, frameon=False, fontsize=10,
                      handlelength=1, handletextpad=0.6, columnspacing=1.3, labelspacing=0.8)
            ax.set(aspect="equal")
            display_figure(fig)


def render_price_relationships(df: pd.DataFrame) -> None:
    page_intro(
        "PRICE RELATIONSHIPS",
        "What shapes the price?",
        "Explore associations between vehicle specifications and price, then compare categories.",
    )
    numeric_columns = df.select_dtypes(include="number").columns
    correlations = df[numeric_columns].corr()["Price"].drop("Price").dropna().sort_values()
    strongest = correlations.abs().idxmax()
    insight(
        f"{strongest} has the strongest linear association with price in this dataset "
        f"(r = {correlations[strongest]:+.2f}). Correlation describes an association; it does not establish cause.",
        label="READING THE DATA",
    )

    correlation_column, scatter_column = st.columns(2)
    with correlation_column, st.container(border=True, key="chart-correlations"):
        chart_header("Price connections", "Cyan indicates a positive correlation; rose indicates a negative one.")
        fig, ax = plt.subplots(figsize=(8, 6.7))
        colors = [COLORS["rose"] if value < 0 else COLORS["cyan"] for value in correlations]
        bars = ax.barh(correlations.index, correlations.values, height=0.6, color=colors, alpha=0.9)
        style_axis(ax, grid="x")
        ax.axvline(0, color=COLORS["muted"], linewidth=0.8, alpha=0.7)
        ax.bar_label(bars, labels=[f"{value:+.2f}" for value in correlations], padding=5,
                     fontsize=10, color=COLORS["text"])
        ax.set(xlabel="Pearson correlation with price", ylabel="", xlim=(-1.15, 1.15))
        ax.set_xticks([-1, -0.5, 0, 0.5, 1])
        display_figure(fig)

    with scatter_column, st.container(border=True, key="chart-price-scatter"):
        chart_header("Explore a relationship", "Each point is a vehicle. The line shows the fitted linear trend.")
        numeric_features = [column for column in numeric_columns if column != "Price"]
        default_feature = "Horsepower" if "Horsepower" in numeric_features else numeric_features[0]
        feature = st.selectbox("Compare price with", numeric_features,
                               index=numeric_features.index(default_feature), key="price_numeric_feature")
        fig, ax = plt.subplots(figsize=(8, 5.9))
        sns.regplot(
            data=df, x=feature, y="Price", ax=ax, color=COLORS["violet"],
            scatter_kws={"alpha": 0.72, "s": 43, "color": COLORS["cyan"],
                         "edgecolor": COLORS["panel"], "linewidths": 0.6},
            line_kws={"color": COLORS["violet"], "linewidth": 2.2},
        )
        style_axis(ax, grid="y")
        ax.set(xlabel=_feature_label(feature), ylabel="Vehicle price (USD)")
        _price_axis(ax)
        display_figure(fig)
        st.caption(f"Pearson r = {correlations[feature]:+.2f} · Shaded band: 95% confidence interval for the fitted trend.")

    with st.container(border=True, key="chart-price-categories"):
        chart_header("Price across categories", "Compare the median, spread and outliers within each vehicle group.")
        category_options = ["Body Style", "Fuel Type", "Drive Wheels", "Aspiration", "Engine Type", "Cylinders"]
        category = st.selectbox("Compare price across categories", category_options, key="price_category")
        medians = df.groupby(category, observed=True)["Price"].median().sort_values()
        fig, ax = plt.subplots(figsize=(13, 4.5))
        sns.boxplot(
            data=df, x=category, y="Price", order=medians.index,
            hue=category, hue_order=medians.index,
            palette=category_colors(category, medians.index),
            legend=False, width=0.48, saturation=0.75, linewidth=1.3,
            medianprops={"color": COLORS["text"], "linewidth": 2},
            whiskerprops={"color": COLORS["muted"]},
            capprops={"color": COLORS["muted"]},
            flierprops={"marker": "o", "markerfacecolor": COLORS["panel"],
                        "markeredgecolor": COLORS["muted"], "markersize": 4},
            ax=ax,
        )
        style_axis(ax, grid="y")
        ax.set(xlabel="", ylabel="Vehicle price (USD)")
        ax.set_xticks(range(len(medians)), [_category_label(label) for label in medians.index])
        _price_axis(ax)
        display_figure(fig)
        st.caption("Groups are ordered by median price. The box contains the middle 50% of prices; the line marks the median.")
