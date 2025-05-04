import streamlit as st
from home import show_home
from prediction import show_prediction
from contact import show_contact
from about import show_about

st.set_page_config(page_title="TransPolymer", layout="wide", page_icon="🧪")

# Sidebar for navigation
st.sidebar.title("🔗 Navigation")
page = st.sidebar.radio("Go to", ["Home", "Prediction", "Contact Us", "About"])

# Routing logic
if page == "Home":
    show_home()
elif page == "Prediction":
    show_prediction()
elif page == "Contact Us":
    show_contact()
elif page == "About":
    show_about()
