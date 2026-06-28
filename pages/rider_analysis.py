import streamlit as st
import pandas as pd

from src.data import load_data, add_norm_columns
from src.charts import (
    CHART_CONFIG,
    make_time_chart,
    make_rank_chart,
    make_starting_number_chart,
)
from src.helpers import get_translator

_ = get_translator(st.session_state.get("lang", "en"))


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Header
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
logo_col, link_col = st.columns([1, 10])
with logo_col:
    st.image("image/logo_gardenissima_badge.svg", width=80)
with link_col:
    st.page_link("pages/home.py", label="Garden[V]issima")
st.markdown("<hr style='margin: 0.2rem 0'>", unsafe_allow_html=True)


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Page Top overview
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
st.title(_("Rider Analysis"))

with st.expander(_("ℹ️ Category labels")):
    st.markdown(
        _(
            "Categories ending in **(P)** are the scored/ranked group (FIS/FISI points). "
            "**(NP)** is the unscored recreational group. "
            "**(P+NP)** means the two groups were combined into a single start list that year. "
            "Categories without a suffix (e.g. Atlete FIS, Giornalisti) have no scoring split."
        )
    )

with st.expander(_("ℹ️ Shorter track 2017")):
    st.markdown(
        _(
            "Due to conditions the race was shortened in the the year 2017, consequently "
            "leading to shorter race times.Consider this when comparing."
        )
    )



normalized = st.toggle(
    _("Normalize data"),
    value=False,
    help=_("Time: gap to leader · Rank: overall rank · Starting number: % of field"),
)

tab1, tab2 = st.tabs([_("Rider History"), _("Head-to-Head")])


# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Graphs and Analysis Output
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
df = load_data()
all_names = sorted(df["name"].dropna().unique())

tbl_cols_mapping = {
    "name":           _("Name"),
    "year":           _("Year"),
    "starting_number": _("Starting Number"),
    "category_norm":  _("Class"),
    "position":       _("Rank (group)"),
    "overall_rank":   _("Rank (overall)"),
    "time":           _("Time"),
    "time_delta_fmt": _("Time (behind best)"),
}

# --- Tab 1: Rider History ------------------------------------------------------
with tab1:
    rider = st.selectbox(_("Select rider"), all_names, index=None, placeholder=_("Type to search…"))

    if rider:
        rd = df[df["name"] == rider].sort_values("year")

        years_part = sorted(rd["year"].unique())
        best_rank = rd["position"].min()
        best_time = rd.loc[rd["time_seconds"].idxmin(), "time"] if rd["time_seconds"].notna().any() else "—"

        c1, c2, c3 = st.columns(3)
        c1.metric(_("Years"), f"{len(years_part)} ({years_part[0]}–{years_part[-1]})")
        c2.metric(_("Best rank"), int(best_rank) if pd.notna(best_rank) else "—")
        c3.metric(_("Best time"), best_time)

        rd = add_norm_columns(rd)

        st.plotly_chart(make_time_chart(rd, _("Time across years"), normalized=normalized, _=_),
                        use_container_width=True, config=CHART_CONFIG)
        st.plotly_chart(make_rank_chart(rd, _("Rank across years"), normalized=normalized, _=_),
                        use_container_width=True, config=CHART_CONFIG)
        st.plotly_chart(make_starting_number_chart(rd, _("Starting number across years"), normalized=normalized, _=_),
                        use_container_width=True, config=CHART_CONFIG)

        st.dataframe(
            rd[["year", "category_norm", "position", "overall_rank", "time", "time_delta_fmt", "starting_number"]]
            .rename(columns=tbl_cols_mapping)
            .reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
        )


# --- Tab 2: Head-to-Head -------------------------------------------------------
with tab2:
    selected = st.multiselect(_("Select riders (up to 5)"), all_names, max_selections=5)

    if selected:
        sub = df[df["name"].isin(selected)]

        cats = sorted(sub["category_norm"].unique())
        cat_filter = st.selectbox(_("Filter by category (optional)"), [_("All")] + cats)
        if cat_filter != _("All"):
            sub = sub[sub["category_norm"] == cat_filter]

        sub = add_norm_columns(sub)

        st.plotly_chart(make_time_chart(sub, _("Time comparison"), normalized=normalized, _=_),
                        use_container_width=True, config=CHART_CONFIG)
        st.plotly_chart(make_rank_chart(sub, _("Rank comparison"), normalized=normalized, _=_),
                        use_container_width=True, config=CHART_CONFIG)
        st.plotly_chart(make_starting_number_chart(sub, _("Starting number comparison"), normalized=normalized, _=_),
                        use_container_width=True, config=CHART_CONFIG)

        st.dataframe(
            sub[["year", "name", "category_norm", "position", "overall_rank", "time", "time_delta_fmt", "starting_number"]]
            .sort_values(["year", "position"])
            .rename(columns=tbl_cols_mapping)
            .reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
        )
