import streamlit as st
from login import login
from signup import signup
import home
import prediction
import about
import contact

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'signup' not in st.session_state:
    st.session_state.signup = False

# Sign-up flow
if st.session_state.signup:
    signup()

# Logged-in flow
elif st.session_state.logged_in:
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ("Home", "Prediction", "About", "Contact"))

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False

    if page == "Home":
        home.show()
    elif page == "Prediction":
        prediction.show()
    elif page == "About":
        about.show()
    elif page == "Contact":
        contact.show()

# Login flow
else:
    if login():  # This now returns True when credentials are correct
        st.session_state.logged_in = True