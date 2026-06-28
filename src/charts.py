import gettext
import pandas as pd
import plotly.graph_objects as go

from src.data import (fill_year_gaps,
                      get_dataset_years
                      )
from src.helpers import (fmt_delta,
                         fmt_time
                         )

CHART_HEIGHT = 350
CHART_CONFIG = {"displayModeBar": False, "scrollZoom": False}
DEFAULT_COLORS = [
    "#E30613",  # primary red
    "#58B2CF",  # secondary blue
    "#E07B39",  # warm amber
    "#1C6B52",  # forest green
    "#8C756B",  # warm stone (from grey palette)
]

_ = gettext.gettext


def _year_axis(fig):
    dataset_years = get_dataset_years()
    fig.update_xaxes(tickmode="array", tickvals=dataset_years, ticktext=[str(y) for y in dataset_years])


def _rank_axis(fig):
    fig.update_yaxes(autorange="reversed", tickformat="d")


def _time_axis(fig, series: pd.Series, _=_):
    vals = series.dropna()
    if vals.empty:
        return
    lo, hi = vals.min(), vals.max()
    pad = max((hi - lo) * 0.15, 5)
    lo_tick = (int(lo - pad) // 30) * 30
    hi_tick = (int(hi + pad) // 30) * 30 + 30
    tick_vals = list(range(lo_tick, hi_tick + 1, 30))
    tick_text = [fmt_time(v) for v in tick_vals]
    fig.update_yaxes(tickvals=tick_vals, ticktext=tick_text, title_text=_("Time"), autorange="reversed")


def _time_delta_axis(fig, series: pd.Series, _=_):
    vals = series.dropna()
    if vals.empty:
        return
    hi = vals.max()
    pad = max(hi * 0.15, 5)
    hi_tick = (int(hi + pad) // 30) * 30 + 30
    tick_vals = list(range(0, hi_tick + 1, 30))
    tick_text = [fmt_delta(v) for v in tick_vals]
    fig.update_yaxes(tickvals=tick_vals, ticktext=tick_text, title_text=_("Time behind leader"), autorange="reversed")


def make_time_chart(sub: pd.DataFrame, title: str, normalized=False, _=_):
    fig = go.Figure()
    y_col = "time_delta" if normalized else "time_seconds"
    riders = sub["name"].unique() if "name" in sub.columns else [None]
    for i, rider in enumerate(riders):
        raw = sub[sub["name"] == rider].sort_values("year")
        rd = fill_year_gaps(raw)
        color = DEFAULT_COLORS[i % len(DEFAULT_COLORS)]
        if normalized:
            customdata = rd[["time", "time_delta_fmt", "category_norm", "position", "starting_number"]].values
            hovertemplate = (
                "<b>%{x}</b><br>"
                f"{_('Behind leader')}: %{{customdata[1]}}<br>"
                f"{_('Time')}: %{{customdata[0]}}<br>"
                f"{_('Category')}: %{{customdata[2]}}<br>"
                f"{_('Rank')}: %{{customdata[3]}}<br>"
                f"{_('Starting number')}: %{{customdata[4]}}<extra></extra>"
            )
        else:
            customdata = rd[["time", "category_norm", "position", "starting_number"]].values
            hovertemplate = (
                "<b>%{x}</b><br>"
                f"{_('Time')}: %{{customdata[0]}}<br>"
                f"{_('Category')}: %{{customdata[1]}}<br>"
                f"{_('Rank')}: %{{customdata[2]}}<br>"
                f"{_('Starting number')}: %{{customdata[3]}}<extra></extra>"
            )
        fig.add_trace(go.Scatter(
            x=raw["year"], y=raw[y_col],
            mode="lines",
            name=rider,
            showlegend=False,
            hoverinfo="skip",
            line=dict(color=color, dash="dash", width=1),
            opacity=0.4,
        ))
        fig.add_trace(go.Scatter(
            x=rd["year"], y=rd[y_col],
            mode="lines+markers",
            name=rider,
            line=dict(color=color),
            marker=dict(size=11, symbol="star-diamond", line=dict(width=1, color="white")),
            customdata=customdata,
            hovertemplate=hovertemplate,
        ))
    fig.update_layout(
        title=title, height=CHART_HEIGHT,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=-0.2),
        dragmode=False,
    )
    _year_axis(fig)
    if normalized:
        _time_delta_axis(fig, sub[y_col], _)
    else:
        _time_axis(fig, sub[y_col], _)
    return fig


def make_rank_chart(sub: pd.DataFrame, title: str, normalized=False, _=_):
    fig = go.Figure()
    y_col = "overall_rank" if normalized else "position"
    riders = sub["name"].unique() if "name" in sub.columns else [None]
    for i, rider in enumerate(riders):
        raw = sub[sub["name"] == rider].sort_values("year")
        rd = fill_year_gaps(raw)
        color = DEFAULT_COLORS[i % len(DEFAULT_COLORS)]
        if normalized:
            customdata = rd[["time", "category_norm", "starting_number", "position"]].values
            hovertemplate = (
                "<b>%{x}</b><br>"
                f"{_('Overall rank')}: %{{y}}<br>"
                f"{_('Category rank')}: %{{customdata[3]}}<br>"
                f"{_('Time')}: %{{customdata[0]}}<br>"
                f"{_('Category')}: %{{customdata[1]}}<br>"
                f"{_('Starting number')}: %{{customdata[2]}}<extra></extra>"
            )
        else:
            customdata = rd[["time", "category_norm", "starting_number"]].values
            hovertemplate = (
                "<b>%{x}</b><br>"
                f"{_('Rank')}: %{{y}}<br>"
                f"{_('Time')}: %{{customdata[0]}}<br>"
                f"{_('Category')}: %{{customdata[1]}}<br>"
                f"{_('Starting number')}: %{{customdata[2]}}<extra></extra>"
            )
        fig.add_trace(go.Scatter(
            x=raw["year"], y=raw[y_col],
            mode="lines",
            name=rider,
            showlegend=False,
            hoverinfo="skip",
            line=dict(color=color, dash="dash", width=1),
            opacity=0.4,
        ))
        fig.add_trace(go.Scatter(
            x=rd["year"], y=rd[y_col],
            mode="lines+markers",
            name=rider,
            line=dict(color=color),
            marker=dict(size=11, symbol="star-square", line=dict(width=1, color="white")),
            customdata=customdata,
            hovertemplate=hovertemplate,
        ))
    fig.update_layout(
        title=title, height=CHART_HEIGHT,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=-0.2),
        dragmode=False,
    )
    _year_axis(fig)
    _rank_axis(fig)
    if normalized:
        fig.update_yaxes(tickformat="d", title_text=_("Overall rank across all categories (1 = best)"))
    else:
        fig.update_yaxes(title_text=_("Rank (1 = best)"))
    return fig


def make_starting_number_chart(sub: pd.DataFrame, title: str, normalized=False, _=_):
    fig = go.Figure()
    y_col = "starting_pct" if normalized else "starting_number"
    riders = sub["name"].unique() if "name" in sub.columns else [None]
    for i, rider in enumerate(riders):
        raw = sub[sub["name"] == rider].sort_values("year")
        rd = fill_year_gaps(raw)
        color = DEFAULT_COLORS[i % len(DEFAULT_COLORS)]
        if normalized:
            customdata = rd[["category_norm", "position", "time", "starting_pct_fmt", "starting_number"]].values
            hovertemplate = (
                "<b>%{x}</b><br>"
                f"{_('Starting %')}: %{{customdata[3]}}<br>"
                f"{_('Starting number')}: %{{customdata[4]}}<br>"
                f"{_('Category')}: %{{customdata[0]}}<br>"
                f"{_('Rank')}: %{{customdata[1]}}<br>"
                f"{_('Time')}: %{{customdata[2]}}<extra></extra>"
            )
        else:
            customdata = rd[["category_norm", "position", "time"]].values
            hovertemplate = (
                "<b>%{x}</b><br>"
                f"{_('Starting number')}: %{{y}}<br>"
                f"{_('Category')}: %{{customdata[0]}}<br>"
                f"{_('Rank')}: %{{customdata[1]}}<br>"
                f"{_('Time')}: %{{customdata[2]}}<extra></extra>"
            )
        fig.add_trace(go.Scatter(
            x=raw["year"], y=raw[y_col],
            mode="lines",
            name=rider,
            showlegend=False,
            hoverinfo="skip",
            line=dict(color=color, dash="dash", width=1),
            opacity=0.4,
        ))
        fig.add_trace(go.Scatter(
            x=rd["year"], y=rd[y_col],
            mode="lines+markers",
            name=rider,
            line=dict(color=color),
            marker=dict(size=11, symbol="star-triangle-up", line=dict(width=1, color="white")),
            customdata=customdata,
            hovertemplate=hovertemplate,
        ))
    fig.update_layout(
        title=title, height=CHART_HEIGHT,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=-0.2),
        dragmode=False,
    )
    _year_axis(fig)
    fig.update_yaxes(autorange="reversed")
    if normalized:
        fig.update_yaxes(ticksuffix="%", tickformat=".0f", title_text=_("Starting position % of field (lower = better)"))
    else:
        fig.update_yaxes(tickformat="d", title_text=_("Starting number (lower = better seeding)"))
    return fig


# ISO code → (flag emoji, full name)
_COUNTRY_INFO = {
    "AT": ("🇦🇹", "Austria"),
    "IT": ("🇮🇹", "Italy"),
    "DE": ("🇩🇪", "Germany"),
    "CZ": ("🇨🇿", "Czech Republic"),
    "PL": ("🇵🇱", "Poland"),
    "CH": ("🇨🇭", "Switzerland"),
    "SI": ("🇸🇮", "Slovenia"),
    "SK": ("🇸🇰", "Slovakia"),
    "UA": ("🇺🇦", "Ukraine"),
    "JP": ("🇯🇵", "Japan"),
    "AR": ("🇦🇷", "Argentina"),
    "US": ("🇺🇸", "USA"),
    "NL": ("🇳🇱", "Netherlands"),
    "GB": ("🇬🇧", "Great Britain"),
    "LI": ("🇱🇮", "Liechtenstein"),
    "FR": ("🇫🇷", "France"),
    "CA": ("🇨🇦", "Canada"),
    }

# Hardcoded colors for the main countries — distinct and legible
_COUNTRY_FIXED_COLORS = {
    "AT": "#E30613",  # Austria primary red
    "IT": "#009246",  # Italian green
    "DE": "#FFCC00",  # German gold
    "CZ": "#1A5EA8",  # Czech blue
    "CH": "#58B2CF",  # Switzerland secondary blue
}

# Fallback palette for countries without a fixed color
_COUNTRY_FALLBACK_COLORS = ["#E07B39", "#8C756B", "#3D9970", "#A0C4D8", "#C4A882"]


# Normalise non-standard codes to their canonical ISO equivalent
_CODE_ALIASES = {"SL": "SI", "GM": "DE"}


def _country_label(code: str) -> str:
    flag, name = _COUNTRY_INFO.get(code, ("🏳", code))
    return f"{flag} {name}"


def make_country_chart(df: pd.DataFrame, _=gettext.gettext):
    """Stacked bar chart of country share per year (top 8 countries, rest → Other)."""
    df = df.copy()
    df["country"] = df["country"].replace(_CODE_ALIASES)
    top_codes = df.groupby("country").size().nlargest(8).index.tolist()
    label_other = f"🏳 {_('Other')}"

    cy = df.groupby(["year", "country"]).size().reset_index(name="count")
    cy["total"] = cy.groupby("year")["count"].transform("sum")
    cy["share"] = cy["count"] / cy["total"] * 100
    cy["label"] = cy["country"].apply(
        lambda c: _country_label(c) if c in top_codes else label_other
    )
    plot_data = cy.groupby(["year", "label"])["share"].sum().reset_index()

    # Order: top countries first (by total share), Other last
    order = [_country_label(c) for c in top_codes] + [label_other]
    order = [o for o in order if o in plot_data["label"].values]

    fallback_idx = 0
    fig = go.Figure()
    for code, label in zip(top_codes, order):
        row = plot_data[plot_data["label"] == label]
        if code in _COUNTRY_FIXED_COLORS:
            color = _COUNTRY_FIXED_COLORS[code]
        else:
            color = _COUNTRY_FALLBACK_COLORS[fallback_idx % len(_COUNTRY_FALLBACK_COLORS)]
            fallback_idx += 1
        fig.add_trace(go.Bar(
            x=row["year"], y=row["share"],
            name=label,
            marker_color=color,
            hovertemplate=f"<b>{label}</b><br>{_('Year')}: %{{x}}<br>{_('Share (%)')}: %{{y:.1f}}%<extra></extra>",
        ))

    if label_other in plot_data["label"].values:
        row = plot_data[plot_data["label"] == label_other]
        fig.add_trace(go.Bar(
            x=row["year"], y=row["share"],
            name=label_other,
            marker_color="#B6B2AE",
            hovertemplate=f"<b>{label_other}</b><br>{_('Year')}: %{{x}}<br>{_('Share (%)')}: %{{y:.1f}}%<extra></extra>",
        ))

    dataset_years = get_dataset_years()
    fig.update_layout(
        title=_("Country distribution by year"),
        barmode="stack",
        height=420,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", y=-0.25),
        dragmode=False,
        xaxis=dict(tickmode="array", tickvals=dataset_years, ticktext=[str(y) for y in dataset_years]),
        yaxis=dict(ticksuffix="%", tickformat=".0f", title_text=_("Share (%)"), range=[0, 100]),
    )
    return fig