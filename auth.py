
import streamlit as st
from database import register_user, login_user

def show_authentication():

    st.title("AI Exam Paper Generator")
    st.write("Create assessments using Artificial Intelligence.")

    login_tab, signup_tab = st.tabs(["Sign In", "Sign Up"])

    with login_tab:
        st.subheader("Welcome Back")

        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            login_button = st.form_submit_button("Sign In")

            if login_button:
                if not email or not password:
                    st.error("Please enter email and password.")
                else:
                    user = login_user(email.strip().lower(), password)

                    if user:
                        st.session_state["user"] = user
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

    with signup_tab:
        st.subheader("Create Your Account")

        with st.form("signup_form"):
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            password = st.text_input("Create Password", type="password")
            confirm_password = st.text_input(
                "Confirm Password", type="password"
            )

            signup_button = st.form_submit_button("Sign Up")

            if signup_button:
                if not name.strip() or not email.strip() or not password:
                    st.error("Please fill in all fields.")
                elif "@" not in email or "." not in email.split("@")[-1]:
                    st.error("Enter a valid email address.")
                elif len(password) < 8:
                    st.error("Password must contain at least 8 characters.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    success, message = register_user(
                        name.strip(),
                        email.strip().lower(),
                        password
                    )

                    if success:
                        st.success(message + " Please sign in.")
                    else:
                        st.error(message)

def logout():
    st.session_state.clear()
    st.rerun()
