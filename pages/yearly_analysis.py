import streamlit as st

from src.data import load_data
from src.charts import CHART_CONFIG, make_country_chart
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
st.title(_("Yearly Analysis"))

df = load_data()

st.plotly_chart(
    make_country_chart(df, _=_),
    use_container_width=True,
    config=CHART_CONFIG,
)
