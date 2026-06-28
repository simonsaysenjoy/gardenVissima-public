import streamlit as st

from src.helpers import get_translator

st.set_page_config(page_title="stima", page_icon="🏔", layout="centered")

st.markdown("""
<style>
[data-testid="stPageLink-NavLink"] p {
    color: #31b5e5 !important;
    font-weight: bold !important;
}
[data-testid="stPageLink-NavLink"]:hover p {
    color: #3a9ab8 !important;
}
</style>
""", unsafe_allow_html=True)

LANGUAGES = {"EN English": "en", "DE Deutsch": "de", "IT Italiano": "it"}

# -- Language -------------------------------------------------------------------
lang = LANGUAGES[st.sidebar.selectbox("🌐 Language", list(LANGUAGES.keys()))]
st.session_state["lang"] = lang
_ = get_translator(lang)


# -- Navigation -----------------------------------------------------------------
pg = st.navigation([
    st.Page("pages/home.py",            title=_("Home"),            icon="🏠"),
    st.Page("pages/rider_analysis.py",  title=_("Rider Analysis"),  icon="⛷️"),
    st.Page("pages/yearly_analysis.py", title=_("Yearly Analysis"), icon="📊"),
])
pg.run()
