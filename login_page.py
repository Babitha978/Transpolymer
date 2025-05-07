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

import streamlit as st

def show_login_page():
    st.set_page_config(page_title="TransPolymer Login", layout="centered")

    st.markdown("""
    <style>
        html, body, .stApp {
            margin: 0 !important;
            padding: 0 !important;
            height: 100% !important;
            background-color: #ffffff !important;
        }

        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 2rem !important;
            padding-left: 2rem !important;
            padding-right: 2rem !important;
        }

        header, footer, [data-testid="stHeader"] {
            display: none !important;
        }

        .login-card {
            background-color: #f0f2f6;
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
            max-width: 400px;
            margin: auto;
        }

        .centered-heading {
            text-align: center;
            color: #4B8BBE;
            font-size: 36px;
            margin-bottom: 10px;
        }

        .subheading {
            text-align: center;
            color: #777;
            font-size: 16px;
            margin-bottom: 30px;
        }

        .stButton>button {
            width: 100%;
            padding: 10px;
            background-color: #4B8BBE;
            color: white;
            font-size: 16px;
            border-radius: 6px;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 class='centered-heading'>TransPolymer</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subheading'>Get quick predictions using TransPolymer</p>", unsafe_allow_html=True)

    with st.container():
        with st.form("login_form"):
            st.markdown('<div class="login-card">', unsafe_allow_html=True)

            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")

            login_btn = st.form_submit_button("Login Now")

            st.markdown("</div>", unsafe_allow_html=True)

            if login_btn:
                # Replace with your login logic
                if username == "admin" and password == "123":
                    st.success("Logged in successfully!")
                else:
                    st.error("Invalid username or password.")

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

