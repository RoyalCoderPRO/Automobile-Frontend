"""Distribution and normality views for the automobile dashboard."""

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

from dashboard_ui import (
    COLORS,
    PALETTE,
    category_colors,
    chart_header,
    display_figure,
    insight,
    page_intro,
    style_axis,
)


AXIS_LABELS = {
    "Price": "Price (USD)",
    "Horsepower": "Power (hp)",
    "Engine Size": "Displacement (cu in)",
    "City MPG": "City mileage (mpg)",
    "Highway MPG": "Highway mileage (mpg)",
    "Curb Weight": "Curb weight (lb)",
    "Length": "Length (in)",
    "Height": "Height (in)",
    "Width": "Width (in)",
    "Wheelbase": "Wheelbase (in)",
    "Bore": "Bore (in)",
    "Stroke": "Stroke (in)",
    "Peak RPM": "Engine speed (rpm)",
}


def _format_value(feature: str, value: float) -> str:
    if feature == "Price":
        return f"${value:,.0f}"
    if feature in {"Bore", "Stroke"}:
        return f"{value:.2f}"
    return f"{value:,.1f}".removesuffix(".0")


def _format_numeric_axis(ax: plt.Axes, feature: str) -> None:
    ax.set_xlabel(AXIS_LABELS.get(feature, feature))
    ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    if feature == "Price":
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"${value / 1000:g}k"))
    elif feature in {"Curb Weight", "Peak RPM"}:
        ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}"))


def render_feature_distributions(df: pd.DataFrame) -> None:
    page_intro(
        "FEATURE DISTRIBUTIONS",
        "The shape of the fleet",
        "Explore where vehicles cluster, how widely they vary, and which configurations are most common.",
    )
    insight(
        "Each histogram groups vehicles into 20 intervals. The dashed line marks the median, "
        "with half the observations on either side.",
        label="READING THE CHARTS",
    )

    features = ["Price", "Horsepower", "Engine Size", "City MPG", "Highway MPG", "Curb Weight"]
    for row_start in range(0, len(features), 3):
        columns = st.columns(3, gap="medium")
        for offset, column in enumerate(columns):
            index = row_start + offset
            feature = features[index]
            values = df[feature].dropna()
            with column, st.container(border=True, key=f"chart-histogram-{feature}"):
                chart_header(
                    feature,
                    f"Median {_format_value(feature, values.median())} · {len(values):,} vehicles",
                )
                fig, ax = plt.subplots(figsize=(5.2, 3.5))
                sns.histplot(
                    values,
                    bins=20,
                    color=PALETTE[index % len(PALETTE)],
                    alpha=0.85,
                    edgecolor=COLORS["panel"],
                    linewidth=1.2,
                    ax=ax,
                )
                ax.axvline(values.median(), color=COLORS["text"], linestyle=(0, (4, 3)), linewidth=1.5)
                style_axis(ax)
                _format_numeric_axis(ax, feature)
                ax.set_ylabel("Vehicles")
                ax.yaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
                display_figure(fig)

    st.markdown("#### How vehicle types combine")
    st.caption("Compare body styles by fuel and drive layout, then explore their engine configurations.")
    columns = st.columns(2, gap="medium")
    for column, hue in zip(columns, ("Fuel Type", "Drive Wheels")):
        with column, st.container(border=True, key=f"chart-body-mix-{hue}"):
            chart_header(f"Body style × {hue.lower()}", "Stacked segments show the number of vehicles in each group.")
            counts = pd.crosstab(df["Body Style"], df[hue])
            fig, ax = plt.subplots(figsize=(7, 4.5))
            counts.plot(
                kind="bar",
                stacked=True,
                color=category_colors(hue, counts.columns),
                width=0.62,
                edgecolor=COLORS["panel"],
                linewidth=1,
                ax=ax,
            )
            style_axis(ax)
            ax.set(xlabel="", ylabel="Vehicles")
            ax.set_xticks(range(len(counts)), [str(label).title() for label in counts.index], rotation=0)
            ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            ax.margins(y=0.2)
            ax.bar_label(ax.containers[-1], labels=counts.sum(axis=1).astype(str), padding=5, fontsize=11, color=COLORS["text"])
            handles, labels = ax.get_legend_handles_labels()
            labels = [label.upper() if hue == "Drive Wheels" else label.title() for label in labels]
            ax.legend(handles, labels, loc="upper left", bbox_to_anchor=(0, 1.13), ncol=len(labels), frameon=False, fontsize=10)
            display_figure(fig)

    columns = st.columns(2, gap="medium")
    for column, feature, title, accent in (
        (columns[0], "Cylinders", "Cylinder counts", COLORS["violet"]),
        (columns[1], "Engine Type", "Engine architecture", COLORS["cyan"]),
    ):
        with column, st.container(border=True, key=f"chart-engine-counts-{feature}"):
            chart_header(title, "Vehicle counts for each configuration in the dataset.")
            counts = df[feature].value_counts().sort_index()
            fig, ax = plt.subplots(figsize=(7, 3.8))
            colors = category_colors(feature, counts.index) if feature == "Engine Type" else accent
            bars = ax.bar(range(len(counts)), counts.values, color=colors, width=0.6, alpha=0.9)
            style_axis(ax)
            ax.set(xlabel="Cylinders" if feature == "Cylinders" else "", ylabel="Vehicles")
            ax.set_xticks(range(len(counts)), [str(label).upper() for label in counts.index])
            ax.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            ax.margins(y=0.17)
            ax.bar_label(bars, padding=5, fontsize=11, color=COLORS["text"])
            display_figure(fig)


def render_distribution_shape(df: pd.DataFrame) -> None:
    page_intro(
        "NORMALITY",
        "Beyond the bell curve",
        "Compare observed distributions with a fitted normal curve, then inspect asymmetry and normality across features.",
    )
    features = [
        "Length", "Height", "Highway MPG", "Peak RPM", "Bore", "City MPG",
        "Curb Weight", "Stroke", "Width", "Wheelbase", "Insurance Risk Score",
        "Horsepower", "Engine Size", "Price", "Compression Ratio",
    ]
    with st.container(border=True, key="chart-normality-controls"):
        chart_header("Choose your comparisons", "Each normal curve uses the selected feature’s sample mean and standard deviation.")
        selected = st.multiselect(
            "Features to compare with a normal curve",
            features,
            default=["Length", "Highway MPG", "Price"],
        )
    if not selected:
        st.info("Choose a feature above to display its distribution. The full statistical scorecard is available below.")

    for row_start in range(0, len(selected), 2):
        columns = st.columns(2, gap="medium")
        for column, feature in zip(columns, selected[row_start: row_start + 2]):
            with column, st.container(border=True, key=f"chart-normality-{feature}"):
                values = df[feature].dropna().astype(float)
                if len(values) < 3 or values.nunique() < 2:
                    chart_header(feature)
                    st.info(f"Not enough variation in {feature} for a KDE and normal curve.")
                    continue
                mean, std = values.mean(), values.std()
                chart_header(
                    feature,
                    f"Mean {_format_value(feature, mean)} · Standard deviation {_format_value(feature, std)} · Skew {values.skew():.2f}",
                )
                x = np.linspace(values.min() - std, values.max() + std, 300)
                fig, ax = plt.subplots(figsize=(7, 4))
                sns.histplot(
                    values,
                    bins=20,
                    stat="density",
                    color=COLORS["cyan"],
                    alpha=0.17,
                    edgecolor=COLORS["panel"],
                    linewidth=0.8,
                    ax=ax,
                )
                sns.kdeplot(values, color=COLORS["cyan"], linewidth=2.5, label="Observed KDE", ax=ax)
                ax.plot(x, stats.norm.pdf(x, mean, std), color=COLORS["amber"], linewidth=2, linestyle=(0, (5, 3)), label="Fitted normal")
                style_axis(ax)
                _format_numeric_axis(ax, feature)
                ax.set_ylabel("Density")
                ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
                ax.legend(loc="upper right", frameon=True, fontsize=10)
                display_figure(fig)

    insight(
        "Skewness near zero suggests symmetry. A Shapiro–Wilk p-value below 0.05 provides evidence "
        "against normality; a higher value does not prove that a feature is normally distributed.",
        label="INTERPRETING THE SCORECARD",
    )
    with st.container(border=True, key="chart-normality-scorecard"):
        chart_header("Normality scorecard", "All numeric features below · Kurtosis is excess kurtosis (a normal curve has value 0).")
        scorecard = []
        for feature in features:
            if feature not in df.columns:
                continue
            values = df[feature].dropna().astype(float)
            if len(values) < 3 or values.nunique() < 2:
                continue
            scorecard.append(
                {
                    "Feature": feature,
                    "Skewness": values.skew(),
                    "Kurtosis": values.kurtosis(),
                    "Shapiro-Wilk p": stats.shapiro(values.iloc[:5000]).pvalue,
                }
            )
        if scorecard:
            table = pd.DataFrame(scorecard).set_index("Feature")
            styled = table.style.format({"Skewness": "{:.4f}", "Kurtosis": "{:.4f}", "Shapiro-Wilk p": "{:.3g}"})
            styled = styled.bar(subset=["Skewness"], align="zero", color=["#493d64", "#17445b"])
            st.dataframe(styled, width="stretch", height=min(36 * (len(table) + 1) + 3, 590))
        else:
            st.info("The scorecard needs at least three observations and some variation in each feature.")
