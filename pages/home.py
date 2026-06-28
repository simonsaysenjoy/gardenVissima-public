import streamlit as st

from src.helpers import get_translator

_ = get_translator(st.session_state.get("lang", "en"))

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Intro Title Page
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
title_col, logo_col = st.columns([2, 1])
with title_col:
    st.title("Garden[V]issima")
    st.subheader(_("A visual explorer of results from the Gardenissima."))
with logo_col:
    st.image("image/logo_gardenissima_badge.svg", width=400)
st.markdown(
    _(
        "This is a non-commercial application to visualize results of the "
        "[**Gardenissima**](https://www.gardenissima.it/en/) ski race in Val Gardena, "
        "Südtirol/Alto Adige."
    )
)
st.caption("🌐 Change language in the sidebar · Sprache in der Seitenleiste ändern · Cambia lingua nella barra laterale")

# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
# Overview of Sub-Pages
# - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
st.divider()

col1, col2 = st.columns(2)

with col1:
    st.page_link("pages/rider_analysis.py", label=f"**⛷️ {_('Rider Analysis')}**")
    st.caption(_("Search and compare individual riders across all years."))

with col2:
    st.page_link("pages/yearly_analysis.py", label=f"**📊 {_('Yearly Analysis')}**")
    st.caption(_("Explore year-by-year trends and distributions."))

st.divider()

st.markdown(
    _(
        "Created by [**Simon Landauer**](https://github.com/simonsaysenjoy) 2026.\n"
        "\n"
        "Open source - logo and data used with "
        "kind permission of **Associazione Turistica Selva Val Gardena / "
        "Tourismusverein Wolkenstein**."
    )
)