import base64
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats


st.set_page_config(
    page_title="Automobile EDA Dashboard",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path, na_values="?")
    numeric_columns = [
        "normalized-losses",
        "bore",
        "stroke",
        "horsepower",
        "peak-rpm",
        "price",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=["price"]).copy()
    df["num-of-doors"] = df["num-of-doors"].fillna(df["num-of-doors"].mode().iloc[0])

    median_fill_columns = ["normalized-losses", "bore", "stroke", "horsepower", "peak-rpm"]
    for column in median_fill_columns:
        df[column] = df[column].fillna(df[column].median())

    df["num-of-cylinders"] = df["num-of-cylinders"].map(
        {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "twelve": 12}
    )
    df["num-of-doors"] = df["num-of-doors"].map({"two": 2, "four": 4})
    df = df.rename(
        columns={
            "symboling": "Risk Rating",
            "normalized-losses": "Insurance Risk Score",
            "make": "Company",
            "fuel-type": "Fuel Type",
            "aspiration": "Aspiration",
            "num-of-doors": "Doors",
            "body-style": "Body Style",
            "drive-wheels": "Drive Wheels",
            "engine-location": "Engine Location",
            "wheel-base": "Wheelbase",
            "length": "Length",
            "width": "Width",
            "height": "Height",
            "curb-weight": "Curb Weight",
            "engine-type": "Engine Type",
            "num-of-cylinders": "Cylinders",
            "engine-size": "Engine Size",
            "fuel-system": "Fuel System",
            "bore": "Bore",
            "stroke": "Stroke",
            "compression-ratio": "Compression Ratio",
            "horsepower": "Horsepower",
            "peak-rpm": "Peak RPM",
            "city-mpg": "City MPG",
            "highway-mpg": "Highway MPG",
            "price": "Price",
        }
    )
    return df


def get_base64_image(image_path: Path) -> str:
    suffix = image_path.suffix.lower().replace(".", "")
    mime_type = "jpeg" if suffix in {"jpg", "jpeg"} else suffix
    encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:image/{mime_type};base64,{encoded}"


def prepare_html_with_embedded_assets(html_file: Path) -> str:
    html_content = html_file.read_text(encoding="utf-8")
    for image_path in html_file.parent.iterdir():
        if image_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".svg", ".webp", ".gif"}:
            continue
        if image_path.name in html_content:
            data_uri = get_base64_image(image_path)
            html_content = html_content.replace(f'"{image_path.name}"', f'"{data_uri}"')
            html_content = html_content.replace(f"'{image_path.name}'", f"'{data_uri}'")
    return html_content


def display_figure(fig: plt.Figure) -> None:
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def configure_visual_theme() -> None:
    sns.set_theme(
        style="darkgrid",
        palette="deep",
        rc={
            "figure.facecolor": "#0a0e1a",
            "axes.facecolor": "#111827",
            "axes.edgecolor": "#1e293b",
            "axes.labelcolor": "#94a3b8",
            "axes.titlecolor": "#e2e8f0",
            "xtick.color": "#94a3b8",
            "ytick.color": "#94a3b8",
            "text.color": "#e2e8f0",
            "grid.color": "#1e293b",
            "legend.facecolor": "#111827",
            "legend.edgecolor": "#1e293b",
            "savefig.facecolor": "#0a0e1a",
        },
    )
    plt.rcParams["figure.dpi"] = 110


def render_filters(df: pd.DataFrame) -> pd.DataFrame:
    with st.sidebar:
        st.header("Filter vehicles")
        selected_companies = st.multiselect("Company", sorted(df["Company"].unique()))
        selected_body_styles = st.multiselect("Body style", sorted(df["Body Style"].unique()))
        selected_fuel_types = st.multiselect("Fuel type", sorted(df["Fuel Type"].unique()))
        minimum_price = int(np.floor(df["Price"].min() / 500) * 500)
        maximum_price = int(np.ceil(df["Price"].max() / 500) * 500)
        price_range = st.slider(
            "Price range",
            min_value=minimum_price,
            max_value=maximum_price,
            value=(minimum_price, maximum_price),
            step=500,
            format="$%d",
        )

    filtered = df
    if selected_companies:
        filtered = filtered[filtered["Company"].isin(selected_companies)]
    if selected_body_styles:
        filtered = filtered[filtered["Body Style"].isin(selected_body_styles)]
    if selected_fuel_types:
        filtered = filtered[filtered["Fuel Type"].isin(selected_fuel_types)]
    return filtered[filtered["Price"].between(*price_range)]


def render_overview(df: pd.DataFrame) -> None:
    st.subheader("At a glance")
    metric_columns = st.columns(4)
    metric_columns[0].metric("Vehicles", f"{len(df):,}")
    metric_columns[1].metric("Median price", f"${df['Price'].median():,.0f}")
    metric_columns[2].metric("Median horsepower", f"{df['Horsepower'].median():,.0f} hp")
    metric_columns[3].metric("Average city mileage", f"{df['City MPG'].mean():.1f} mpg")

    left, right = st.columns((1.2, 1))
    with left:
        counts = df["Company"].value_counts().head(15).sort_values()
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.barplot(x=counts.values, y=counts.index, color="#3b9c8c", ax=ax)
        ax.set(title="Vehicle count by company", xlabel="Vehicles", ylabel="")
        display_figure(fig)

    with right:
        counts = df["Body Style"].value_counts().sort_values()
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.barplot(
            x=counts.values,
            y=counts.index,
            hue=counts.index,
            palette="Set2",
            legend=False,
            ax=ax,
        )
        ax.set(title="Body style mix", xlabel="Vehicles", ylabel="")
        display_figure(fig)

    st.markdown("#### Powertrain mix")
    columns = st.columns(3)
    for ax_column, feature, title in zip(
        columns,
        ["Fuel Type", "Drive Wheels", "Engine Type"],
        ["Fuel type", "Drive wheels", "Engine type"],
    ):
        counts = df[feature].value_counts()
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.pie(
            counts.values,
            labels=counts.index,
            autopct="%1.0f%%",
            startangle=90,
            colors=sns.color_palette("Set2", len(counts)),
        )
        ax.set_title(title, fontweight="bold")
        ax.axis("equal")
        with ax_column:
            display_figure(fig)


def render_price_relationships(df: pd.DataFrame) -> None:
    st.subheader("What relates to vehicle price?")
    numeric_columns = df.select_dtypes(include="number").columns
    correlations = df[numeric_columns].corr()["Price"].drop("Price").dropna().sort_values()

    correlation_column, scatter_column = st.columns((1, 1.4))
    with correlation_column:
        height = max(5, len(correlations) * 0.32)
        fig, ax = plt.subplots(figsize=(8, height))
        colors = ["#d95f59" if value < 0 else "#3b9c8c" for value in correlations]
        correlations.plot(kind="barh", color=colors, ax=ax)
        ax.axvline(0, color="#444444", linewidth=0.8)
        ax.set(title="Numeric feature correlations", xlabel="Pearson correlation", ylabel="")
        display_figure(fig)

    with scatter_column:
        numeric_features = [column for column in numeric_columns if column != "Price"]
        default_feature = "Horsepower" if "Horsepower" in numeric_features else numeric_features[0]
        feature = st.selectbox("Compare price with", numeric_features, index=numeric_features.index(default_feature))
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.regplot(
            data=df,
            x=feature,
            y="Price",
            ax=ax,
            scatter_kws={"alpha": 0.6, "s": 35},
            line_kws={"color": "#c0392b"},
        )
        ax.set_title(f"{feature} vs. price", fontweight="bold")
        display_figure(fig)

    category_options = ["Body Style", "Fuel Type", "Drive Wheels", "Aspiration", "Engine Type", "Cylinders"]
    category = st.selectbox("Compare price across categories", category_options)
    order = df.groupby(category, observed=True)["Price"].median().sort_values().index
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.boxplot(data=df, x=category, y="Price", order=order, color="#80b1d3", ax=ax)
    ax.set_title(f"Price by {category.lower()}", fontweight="bold")
    ax.tick_params(axis="x", rotation=25)
    display_figure(fig)


def render_feature_distributions(df: pd.DataFrame) -> None:
    st.subheader("Feature distributions")
    features = ["Price", "Horsepower", "Engine Size", "City MPG", "Highway MPG", "Curb Weight"]
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    for index, (ax, feature) in enumerate(zip(axes.flat, features)):
        values = df[feature].dropna()
        sns.histplot(values, bins=20, color=sns.color_palette("Set2")[index], edgecolor="white", ax=ax)
        ax.axvline(values.median(), color="#c0392b", linestyle="--", label=f"Median: {values.median():.0f}")
        ax.set_title(feature, fontweight="bold")
        ax.legend(fontsize=8)
    fig.suptitle("Distribution of key numeric features", fontweight="bold")
    display_figure(fig)

    st.markdown("#### How vehicle types combine")
    left, right = st.columns(2)
    for container, hue in zip((left, right), ("Fuel Type", "Drive Wheels")):
        counts = pd.crosstab(df["Body Style"], df[hue])
        fig, ax = plt.subplots(figsize=(7, 4.5))
        counts.plot(kind="bar", stacked=True, color=sns.color_palette("Set2", len(counts.columns)), ax=ax)
        ax.set(title=f"Body style by {hue.lower()}", xlabel="", ylabel="Vehicles")
        ax.tick_params(axis="x", rotation=25)
        ax.legend(title=hue)
        with container:
            display_figure(fig)

    cylinders, engines = st.columns(2)
    for container, feature, title in (
        (cylinders, "Cylinders", "Number of cylinders"),
        (engines, "Engine Type", "Engine type"),
    ):
        counts = df[feature].value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(7, 4))
        counts.plot(kind="bar", color=sns.color_palette("Set2", len(counts)), ax=ax)
        ax.set(title=title, xlabel="", ylabel="Vehicles")
        ax.tick_params(axis="x", rotation=0)
        with container:
            display_figure(fig)


def render_distribution_shape(df: pd.DataFrame) -> None:
    st.subheader("Distribution shape and normality")
    features = [
        "Length",
        "Height",
        "Highway MPG",
        "Peak RPM",
        "Bore",
        "City MPG",
        "Curb Weight",
        "Stroke",
        "Width",
        "Wheelbase",
        "Insurance Risk Score",
        "Horsepower",
        "Engine Size",
        "Price",
        "Compression Ratio",
    ]
    selected = st.multiselect(
        "Features to compare with a normal curve",
        features,
        default=["Length", "Highway MPG", "Price"],
    )

    if selected:
        columns = st.columns(2)
        for index, feature in enumerate(selected):
            values = df[feature].dropna().astype(float)
            if len(values) < 3 or values.nunique() < 2:
                st.info(f"Not enough variation in {feature} for a KDE and normal curve.")
                continue
            mean = values.mean()
            std = values.std()
            x = np.linspace(values.min() - std, values.max() + std, 300)
            fig, ax = plt.subplots(figsize=(7, 4))
            sns.histplot(values, bins=20, stat="density", color="#80b1d3", alpha=0.3, ax=ax)
            sns.kdeplot(values, color="#e74c3c", linewidth=2, label="Observed KDE", ax=ax)
            ax.plot(x, stats.norm.pdf(x, mean, std), color="#2c3e50", linestyle="--", label="Fitted normal")
            ax.set_title(f"{feature}: skew {values.skew():.2f}", fontweight="bold")
            ax.set_ylabel("Density")
            ax.legend()
            with columns[index % 2]:
                display_figure(fig)

    scorecard_features = [feature for feature in features if feature in df.columns]
    scorecard = []
    for feature in scorecard_features:
        values = df[feature].dropna().astype(float)
        if len(values) < 3 or values.nunique() < 2:
            continue
        sample = values.iloc[:5000]
        scorecard.append(
            {
                "Feature": feature,
                "Skewness": values.skew(),
                "Kurtosis": values.kurtosis(),
                "Shapiro-Wilk p": stats.shapiro(sample).pvalue,
            }
        )
    st.dataframe(pd.DataFrame(scorecard).set_index("Feature").style.format("{:.4f}"), width="stretch")


def render_engine_explorer() -> None:
    html_file = Path(__file__).parent / "engine_explorer.html"
    if not html_file.exists():
        st.warning(f"Engine explorer not found: {html_file.name}")
        return
    st.iframe(prepare_html_with_embedded_assets(html_file), height=920, width="stretch")


def main() -> None:
    configure_visual_theme()
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --navy: #0a0e1a;
            --panel: #111827;
            --panel-deep: #0c1929;
            --border: #1e293b;
            --text: #e2e8f0;
            --muted: #94a3b8;
            --cyan: #38bdf8;
            --violet: #818cf8;
        }
        html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background: var(--navy) !important;
            color: var(--text) !important;
        }
        [data-testid="stHeader"], [data-testid="stToolbar"] {
            background: var(--navy) !important;
        }
        [data-testid="stSidebar"] {
            background: #0d1423 !important;
            border-right: 1px solid var(--border);
        }
        [data-testid="stSidebar"] > div:first-child {
            background: #0d1423 !important;
        }
        .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
        .stApp, .stApp p, .stApp label, .stApp [data-testid="stCaptionContainer"] {
            color: var(--text);
        }
        .stApp [data-testid="stCaptionContainer"], .stApp small {
            color: var(--muted) !important;
        }
        .stApp h1 {
            color: var(--cyan) !important;
            background: linear-gradient(90deg, var(--cyan), var(--violet), #f472b6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stApp h2, .stApp h3, .stApp h4 {color: var(--text) !important;}
        [data-testid="stMetric"] {
            background: linear-gradient(135deg, var(--panel-deep), var(--panel)) !important;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 1rem 1.1rem;
        }
        [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
            color: var(--muted) !important;
        }
        [data-testid="stMetricValue"] {color: var(--cyan) !important;}
        [data-testid="stTabs"] [role="tablist"] {
            border-bottom: 1px solid var(--border);
            gap: 0.4rem;
        }
        [data-testid="stTabs"] button[role="tab"] {
            color: var(--muted) !important;
            border-radius: 8px 8px 0 0;
        }
        [data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
            color: var(--cyan) !important;
            border-bottom-color: var(--cyan) !important;
        }
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stDateInput"] input,
        [data-testid="stTextArea"] textarea {
            background: var(--panel) !important;
            color: var(--text) !important;
            border-color: var(--border) !important;
        }
        [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {
            background: var(--panel) !important;
            color: var(--text) !important;
        }
        [role="option"], [role="option"] * {color: var(--text) !important;}
        [role="option"]:hover {background: #1a2a3a !important;}
        [data-testid="stMultiSelect"] [data-baseweb="tag"] {
            background: #123047 !important;
            color: var(--cyan) !important;
        }
        [data-testid="stSlider"] [role="slider"] {background: var(--cyan) !important;}
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            background: var(--panel) !important;
            color: var(--text) !important;
        }
        [data-testid="stAlert"] {background: var(--panel) !important; color: var(--text) !important;}
        [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] {
            color: var(--text);
        }
        [data-testid="stImage"], [data-testid="stPlotlyChart"] {
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title("Automobile EDA Dashboard")
    st.caption("Explore vehicle mix, technical features, price relationships, and feature distributions.")

    data_path = Path(__file__).parent / "Automobile_data.csv"
    if not data_path.is_file():
        st.error(f"Automobile dataset not found: {data_path}")
        st.stop()
    df = load_data(str(data_path))
    filtered = render_filters(df)
    if filtered.empty:
        st.warning("No vehicles match these filters. Adjust the selections in the sidebar.")
        st.stop()
    st.caption(f"Showing {len(filtered):,} of {len(df):,} vehicles.")

    overview_tab, price_tab, features_tab, normality_tab, explorer_tab = st.tabs(
        ["Overview", "Price relationships", "Feature distributions", "Normality", "Engine explorer"]
    )
    with overview_tab:
        render_overview(filtered)
    with price_tab:
        render_price_relationships(filtered)
    with features_tab:
        render_feature_distributions(filtered)
    with normality_tab:
        render_distribution_shape(filtered)
    with explorer_tab:
        render_engine_explorer()


if __name__ == "__main__":
    main()
