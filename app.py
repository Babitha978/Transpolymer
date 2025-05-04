import streamlit as st
import home
import prediction
import about
import contact

# ✅ Set page config
st.set_page_config(page_title="TransPolymer", layout="wide", page_icon="🧪")

# ✅ Page router using a dictionary
PAGES = {
    "Home": home,
    "Predictions": prediction,
    "About": about,
    "Contact": contact
}

# ✅ Sidebar Navigation
st.sidebar.title("🔗 Navigation")
page = st.sidebar.radio("Select a Page", list(PAGES.keys()))

# ✅ URL parameter override (?page=Contact)
query_params = st.query_params
if "page" in query_params:
    param_page = query_params["page"][0].capitalize()
    if param_page in PAGES:
        page = param_page

# ✅ Load selected page using dictionary
PAGES[page].show()



