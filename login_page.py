import streamlit as st
import bcrypt
from db import get_database

def create_users_collection():
    db = get_database()
    if "users" not in db.list_collection_names():
        db.create_collection("users")

def signup(data):
    db = get_database()
    if db.users.find_one({"username": data["username"]}):
        st.error("Username already exists")
    else:
        hashed = bcrypt.hashpw(data["password"].encode(), bcrypt.gensalt())
        data["password"] = hashed
        db.users.insert_one(data)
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
    st.markdown("""
        <style>
            .main .block-container {
                padding-top: 1rem !important;
                padding-bottom: 1rem !important;
            }
            .login-card {
                background-color: #f0f2f6;
                border-radius: 12px;
                padding: 15px 30px;  /* Reduced padding-top from 25px to 15px */
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                margin-top: 0;  /* Ensure no extra margin on top */
            }
            .centered-heading {
                text-align: center;
                color: #4B8BBE;
            }
            .subheading {
                text-align: center;
                color: gray;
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
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 class='centered-heading'>TransPolymer</h1>", unsafe_allow_html=True)
    st.markdown("<h4 class='subheading'>Get quick predictions using TransPolymer</h4>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)

        col_login, col_signup = st.columns(2)
        with col_login:
            if st.button("Login", key="login_btn"):
                st.session_state.auth_mode = "login"
        with col_signup:
            if st.button("Sign Up", key="signup_btn"):
                st.session_state.auth_mode = "signup"

        if "auth_mode" not in st.session_state:
            st.session_state.auth_mode = "login"

        # Removed the <br> tag to eliminate extra spacing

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
            if st.button("Forgot Password?"):
                st.session_state.auth_mode = "forgot"
                st.rerun()

        # --- Signup Mode ---
        elif st.session_state.auth_mode == "signup":
            role = st.selectbox("Sign up as", ["Scientist", "Student", "Researcher"], key="role")

            username = st.text_input("Username", key="signup_username")
            email = st.text_input("Email", key="signup_email")
            state = st.text_input("State", key="signup_state")
            password = st.text_input("Password", type="password", key="signup_password")

            # Role-specific fields in the desired order
            if role == "Scientist" or role == "Researcher":
                organisation = st.text_input("Organisation", key="signup_organisation")
                signup_data = {
                    "role": role,
                    "username": username,
                    "email": email,
                    "organisation": organisation,
                    "state": state,
                    "password": password
                }
            elif role == "Student":
                student_id = st.text_input("Student ID", key="signup_student_id")
                college_name = st.text_input("College Name", key="signup_college")
                signup_data = {
                    "role": role,
                    "username": username,
                    "student_id": student_id,
                    "college_name": college_name,
                    "email": email,
                    "state": state,
                    "password": password
                }

            if st.button("Create Account"):
                signup(signup_data)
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