import streamlit as st
import bcrypt
from db import get\_database

def create\_users\_collection():
db = get\_database()
if "users" not in db.list\_collection\_names():
db.create\_collection("users")

def signup(username, first\_name, last\_name, email, password):
db = get\_database()
if db.users.find\_one({"username": username}):
st.error("Username already exists")
else:
hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
db.users.insert\_one({
"username": username,
"first\_name": first\_name,
"last\_name": last\_name,
"email": email,
"password": hashed
})
st.success("Account created. Please log in.")

def login\_user(username, password):
db = get\_database()
user = db.users.find\_one({"username": username})
if user:
stored\_password = user\["password"]
if isinstance(stored\_password, str):
stored\_password = stored\_password.encode('utf-8')
if bcrypt.checkpw(password.encode(), stored\_password):
return True
return False

def reset\_password(email, new\_password):
db = get\_database()
user = db.users.find\_one({"email": email})
if user:
hashed = bcrypt.hashpw(new\_password.encode(), bcrypt.gensalt())
db.users.update\_one({"email": email}, {"\$set": {"password": hashed}})
return True
return False

def show\_login\_page():
\# Custom CSS
st.markdown(""" <style>
.main .block-container {
padding-top: 1rem !important;
padding-bottom: 1rem !important;
}
.login-card {
background-color: #f0f2f6;
border-radius: 12px;
padding: 25px 30px;
box-shadow: 0 4px 8px rgba(0,0,0,0.1);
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
} </style>
""", unsafe\_allow\_html=True)

```
# Title and subtitle
st.markdown("<h1 class='centered-heading'>TransPolymer</h1>", unsafe_allow_html=True)
st.markdown("<h4 class='subheading'>Get quick predictions using TransPolymer</h4>", unsafe_allow_html=True)

# Centered form
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("<div class='login-card'>", unsafe_allow_html=True)

    # Auth mode toggle
    col_login, col_signup = st.columns(2)
    with col_login:
        if st.button("Login", key="login_btn"):
            st.session_state.auth_mode = "login"
    with col_signup:
        if st.button("Sign Up", key="signup_btn"):
            st.session_state.auth_mode = "signup"

    # Set default mode
    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"

    st.markdown("<br>", unsafe_allow_html=True)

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
```

why the white space is cmng remove thae white space
