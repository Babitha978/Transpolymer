import streamlit as st
import bcrypt
from db import get_database

# ✅ MUST be the first Streamlit command
st.set_page_config(
    page_title="TransPolymer",
    layout="wide",
    initial_sidebar_state="collapsed",
    page_icon="🧪"
)

def create_users_collection():
    db = get_database()
    if "users" not in db.list_collection_names():
        db.create_collection("users")

def signup(username, first_name, last_name, email, password):
    db = get_database()
    if db.users.find_one({"username": username}):
        st.error("Username already exists")
    else:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
        db.users.insert_one({
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "password": hashed
        })
        st.success("Account created. Please log in.")

def login_user(username, password):
    db = get_database()
    user = db.users.find_one({"username": username})
    if user:
        stored_password = user["password"]
        if isinstance(stored_password, str):
            stored_password = stored_password.encode('utf-8')
        if bcrypt.checkpw(password.encode(), stored_password):
            return True
    return False

def reset_password(email, new_password):
    db = get_database()
    user = db.users.find_one({"email": email})
    if user:
        hashed = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())
        db.users.update_one({"email": email}, {"$set": {"password": hashed}})
        return True
    return False
def show_login_page():
    # Custom CSS
    st.markdown("""
<style>
    html, body, .stApp {
        margin: 0 !important;
        padding: 0 !important;
        height: 100% !important;
        overflow-x: hidden !important;
        overflow-y: auto !important;
        background-color: #1C2526 !important;  /* Dark background */
    }

    .block-container {
        padding-top: 0rem !important;
        padding-bottom: 0rem !important;
        padding-left: 0rem !important;
        padding-right: 0rem !important;
    }

    header, footer, [data-testid="stHeader"] {
        display: none !important;
    }

    .login-card {
        background-color: transparent !important;  /* No background for the card */
        border-radius: 12px;
        padding: 25px 30px;
    }

    .centered-heading {
        text-align: center;
        color: #4B8BBE;
    }

    .subheading {
        text-align: center;
        color: gray;
        margin-bottom: 0 !important;  /* Reduce space below subtitle */
    }

    .stButton > button {
        width: 100%;
        padding: 6px 0;
        font-size: 14px;
        background-color: #4B8BBE;
        color: white;
        border: none;
        border-radius: 5px;
    }

    div[data-baseweb="radio"] > div {
        background-color: #4B8BBE !important;
        color: white !important;
        border-radius: 5px !important;
        margin-top: 0 !important;  /* Remove space above radio buttons */
    }

    .stTextInput > div > div > input {
        background-color: #2E3B3E !important;  /* Dark input field background */
        color: white !important;
        border: none !important;
        border-radius: 5px !important;
    }

    .stTextInput > div > div > label {
        color: white !important;  /* Input label color */
    }
</style>
""", unsafe_allow_html=True)

    # Initialize mode
    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"

    # Title and subtitle
    st.markdown("<h1 class='centered-heading'>TransPolymer</h1>", unsafe_allow_html=True)
    st.markdown("<h4 class='subheading'>Get quick predictions using TransPolymer</h4>", unsafe_allow_html=True)

    # Centered form
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)

        # Auth Mode Toggle using st.radio
        auth_mode = st.radio("Select", ["Login", "Sign Up", "Forgot Password"], 
                             horizontal=True, label_visibility="collapsed")

        st.session_state.auth_mode = {
            "Login": "login",
            "Sign Up": "signup",
            "Forgot Password": "forgot"
        }[auth_mode]

        # --- Login Mode ---
        if st.session_state.auth_mode == "login":
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            if st.button("Login Now"):
                if login_user(username, password):
                    st.session_state.logged_in = True
                    st.success("Login Successful")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
            st.markdown("<a href='#' style='color: #4B8BBE; text-align: center; display: block;'>Forgot Password?</a>", unsafe_allow_html=True)

        # --- Signup Mode ---
        elif st.session_state.auth_mode == "signup":
            username = st.text_input("New Username", key="signup_username")
            first_name = st.text_input("First Name", key="signup_first_name")
            last_name = st.text_input("Last Name", key="signup_last_name")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")

            if st.button("Create Account"):
                signup(username, first_name, last_name, email, password)
                st.session_state.auth_mode = "login"
                st.rerun()

        # --- Forgot Password Mode ---
        elif st.session_state.auth_mode == "forgot":
            email = st.text_input("Enter registered email", key="forgot_email")
            new_password = st.text_input("New password", type="password", key="forgot_password")
            if st.button("Reset Password"):
                if reset_password(email, new_password):
                    st.success("Password reset successful. Please login.")
                    st.session_state.auth_mode = "login"
                    st.rerun()
                else:
                    st.error("Email not found.")

        st.markdown("</div>", unsafe_allow_html=True)