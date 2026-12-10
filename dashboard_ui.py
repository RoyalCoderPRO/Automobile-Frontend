"""Shared presentation helpers for the automobile analytics pages."""

from html import escape

import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st


COLORS = {
    "cyan": "#38bdf8",
    "violet": "#a78bfa",
    "teal": "#2dd4bf",
    "amber": "#fbbf24",
    "rose": "#fb7185",
    "blue": "#60a5fa",
    "text": "#e2e8f0",
    "muted": "#94a3b8",
    "panel": "#111827",
    "border": "#263449",
}
PALETTE = [COLORS[key] for key in ("cyan", "violet", "teal", "amber", "rose", "blue")]
_CATEGORY_ORDER = {
    "Fuel Type": ("gas", "diesel"),
    "Drive Wheels": ("fwd", "rwd", "4wd"),
    "Engine Type": ("ohc", "ohcf", "ohcv", "dohc", "l", "rotor"),
    "Body Style": ("sedan", "hatchback", "wagon", "hardtop", "convertible"),
}


def category_colors(feature: str, labels) -> list[str]:
    """Keep category colors consistent even when charts sort differently."""
    colors = dict(zip(_CATEGORY_ORDER.get(feature, ()), PALETTE))
    return [colors.get(str(label), PALETTE[index % len(PALETTE)]) for index, label in enumerate(labels)]


def configure_visual_theme() -> None:
    sns.set_theme(
        style="ticks",
        palette=PALETTE,
        rc={
            "figure.facecolor": COLORS["panel"],
            "axes.facecolor": COLORS["panel"],
            "axes.edgecolor": COLORS["border"],
            "axes.labelcolor": COLORS["muted"],
            "axes.titlecolor": COLORS["text"],
            "xtick.color": COLORS["muted"],
            "ytick.color": COLORS["muted"],
            "text.color": COLORS["text"],
            "grid.color": COLORS["border"],
            "grid.alpha": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlepad": 16,
            "axes.labelpad": 10,
            "legend.facecolor": COLORS["panel"],
            "legend.edgecolor": COLORS["border"],
            "legend.frameon": False,
            "savefig.facecolor": COLORS["panel"],
            "font.size": 11,
            "axes.labelsize": 11,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "legend.fontsize": 10,
            "figure.dpi": 130,
        },
    )


def dashboard_header(vehicle_count: int, brand_count: int) -> None:
    st.markdown(
        '<header class="dashboard-masthead">'
        '<div class="masthead-copy">'
        '<div class="masthead-eyebrow"><span class="racing-mark" aria-hidden="true"></span>'
        'Automobile data explorer</div>'
        '<h1>Fast cars <span class="title-connector">and</span> '
        '<span class="title-accent">high risks</span></h1>'
        '<p>Performance, price and the patterns behind every vehicle.</p>'
        '</div>'
        '<div class="masthead-meta" aria-label="Dataset summary">'
        f'<div><strong>{vehicle_count:,}</strong><span>Vehicles</span></div>'
        f'<div><strong>{brand_count:,}</strong><span>Brands</span></div>'
        '</div></header>',
        unsafe_allow_html=True,
    )


def page_intro(eyebrow: str, title: str, description: str) -> None:
    st.markdown(
        f'<section class="page-intro"><div class="page-eyebrow">{escape(eyebrow)}</div>'
        f'<h2>{escape(title)}</h2><p>{escape(description)}</p></section>',
        unsafe_allow_html=True,
    )


def chart_header(title: str, description: str = "") -> None:
    detail = f'<p>{escape(description)}</p>' if description else ""
    st.markdown(
        f'<div class="chart-heading"><h3>{escape(title)}</h3>{detail}</div>',
        unsafe_allow_html=True,
    )


def insight(text: str, label: str = "INSIGHT") -> None:
    st.markdown(
        f'<aside class="insight"><span>{escape(label)}</span><p>{escape(text)}</p></aside>',
        unsafe_allow_html=True,
    )


def style_axis(ax: plt.Axes, grid: str = "y") -> None:
    ax.set_axisbelow(True)
    ax.grid(False)
    if grid in {"x", "y", "both"}:
        ax.grid(axis=grid, linewidth=0.65, alpha=0.65)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="both", length=0, pad=7)


def display_figure(fig: plt.Figure) -> None:
    fig.tight_layout(pad=1.1)
    st.pyplot(fig, width="stretch")
    plt.close(fig)
