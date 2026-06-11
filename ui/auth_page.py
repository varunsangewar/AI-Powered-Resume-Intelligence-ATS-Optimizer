import streamlit as st
from database.db_manager import DatabaseManager
from utils.helpers import compute_secure_hash, verify_credential_compliance, sanitize_input_string

def render_authentication_gateway():
    """Renders the clean, standalone workspace identity authorization box interface."""
    st.markdown("<h2 style='text-align: center; color: #1A365D;'>🧬 AI Resume Intelligence Engine</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Secure Candidate Ingestion, Compliance Scoring, & RAG Analytics Core Platform</p>", unsafe_allow_html=True)
    st.markdown("---")

    db = DatabaseManager()

    # Switch views using interactive visual tab columns
    tab_login, tab_register = st.tabs(["🔒 Secure Login Portal", "🔑 Create Engineer Account"])

    with tab_login:
        st.write("### Sign In")
        with st.form("auth_login_form"):
            user_input = st.text_input("Username / Email Key Identifier:")
            pass_input = st.text_input("Secret Verification Key:", type="password")
            submit_btn = st.form_submit_button("Authenticate Access Path", type="primary")

            if submit_btn:
                clean_user = sanitize_input_string(user_input)
                if not clean_user or not pass_input:
                    st.warning("All input authentication entries must be populated.")
                else:
                    user_record = db.get_user_by_username(clean_user)
                    if user_record and verify_credential_compliance(pass_input, user_record["password_hash"]):
                        # Mutate critical session states to unlock system layout modules globally
                        st.session_state["authenticated_user_id"] = user_record["id"]
                        st.session_state["authenticated_username"] = user_record["username"]
                        st.success(f"Access granted! Welcome back, {user_record['username']}.")
                        st.rerun()
                    else:
                        st.error("Invalid authentication credentials provided. Access denied.")

    with tab_register:
        st.write("### Registration Management Console")
        with st.form("auth_registration_form"):
            reg_user = st.text_input("Choose Unique Username Path:")
            reg_pass = st.text_input("Choose Strong Password Key:", type="password")
            reg_confirm = st.text_input("Confirm Selected Key:", type="password")
            register_btn = st.form_submit_button("Provision Access Boundaries")

            if register_btn:
                clean_reg_user = sanitize_input_string(reg_user)
                if len(clean_reg_user) < 3 or len(reg_pass) < 6:
                    st.error("User identifiers must be ≥3 characters. Secret passwords must be ≥6 characters.")
                elif reg_pass != reg_confirm:
                    st.error("Input confirmation keys mismatch. Verify entries.")
                else:
                    hashed = compute_secure_hash(reg_pass)
                    success = db.create_user(clean_reg_user, hashed)
                    if success:
                        st.success("Account provisioned successfully! Proceed to sign-in panel.")
                    else:
                        st.error("Identifier collision. This account path is already registered.")