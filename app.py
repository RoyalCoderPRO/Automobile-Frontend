import base64
from pathlib import Path

import pandas as pd
import streamlit as st

from analytics_distributions import render_distribution_shape, render_feature_distributions
from analytics_market import render_overview, render_price_relationships
from dashboard_ui import configure_visual_theme, dashboard_header


st.set_page_config(
    page_title="Fast cars and high risks",
    page_icon="🚘",
    layout="wide",
    initial_sidebar_state="collapsed",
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


def render_engine_explorer() -> None:
    html_file = Path(__file__).parent / "engine_explorer.html"
    if not html_file.exists():
        st.warning(f"Engine explorer not found: {html_file.name}")
        return
    st.iframe(prepare_html_with_embedded_assets(html_file), height=920, width="stretch")


def main() -> None:
    configure_visual_theme()
    style_path = Path(__file__).parent / "dashboard.css"
    st.markdown(f"<style>{style_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
    data_path = Path(__file__).parent / "Automobile_data.csv"
    if not data_path.is_file():
        st.error(f"Automobile dataset not found: {data_path}")
        st.stop()
    df = load_data(str(data_path))
    dashboard_header(vehicle_count=len(df), brand_count=df["Company"].nunique())

    explorer_tab, overview_tab, price_tab, features_tab, normality_tab = st.tabs(
        [
            ":material/speed: Engine Explorer",
            ":material/dashboard: Overview",
            ":material/currency_exchange: Price relationships",
            ":material/bar_chart: Feature distributions",
            ":material/query_stats: Normality",
        ],
        key="dashboard-navigation",
    )
    with explorer_tab:
        render_engine_explorer()
    with overview_tab:
        render_overview(df)
    with price_tab:
        render_price_relationships(df)
    with features_tab:
        render_feature_distributions(df)
    with normality_tab:
        render_distribution_shape(df)


if __name__ == "__main__":
    main()
