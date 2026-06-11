import streamlit as st

# Global multi-page page view metrics configuration
st.set_page_config(
    page_title="AI Powered Resume Intelligence Engine",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

def init_session_states():
    """Initializes platform runtime global memory states securely using setdefault."""
    st.session_state.setdefault("active_resume_id", None)
    st.session_state.setdefault("active_resume_text", "")
    st.session_state.setdefault("active_jd_text", "")
    st.session_state.setdefault("active_filename", None)
    # Production Account Identity States
    st.session_state.setdefault("authenticated_user_id", None)
    st.session_state.setdefault("authenticated_username", None)

def main():
    init_session_states()
    
    # 1. AUTHENTICATION IDENTITY GATEWAY ROADBLOCK
    if not st.session_state.get("authenticated_user_id"):
        from ui.auth_page import render_authentication_gateway
        render_authentication_gateway()
        return  # Halt runtime compilation to protect underlying evaluation layers

    # 2. RENDER PLATFORM NAVIGATION FOR AUTHENTICATED USERS
    st.sidebar.title("🧬 Intelligence Navigation")
    st.sidebar.write(f"Active Session: **{st.session_state['authenticated_username']}**")
    
    if st.sidebar.button("Logout Server Session", type="secondary"):
        st.session_state["authenticated_user_id"] = None
        st.session_state["authenticated_username"] = None
        st.rerun()
        
    st.sidebar.markdown("---")
    
    selected_view = st.sidebar.radio(
        "Platform Core Modules:",
        [
            "Ingest Profile", 
            "Analytics Dashboard", 
            "ATS Engineering", 
            "Semantic JD Match", 
            "Talent Roadmap", 
            "Conversational RAG",
            "Report Center"
        ]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.caption("⚡ Engine Core: Llama 3.3 & ChromaDB")
    
    active_file = st.session_state.get("active_filename")
    if active_file:
        st.sidebar.success(f"📂 **Active Profile:**\n`{active_file}`")
    else:
        st.sidebar.info("📂 **Active Profile:**\n`None`")

    st.markdown("---")

    # Master Application Routing Matrix using isolated relative imports to block structural leaks
    if selected_view == "Ingest Profile":
        from ui.upload_page import render_upload_interface
        render_upload_interface()
        
    elif selected_view == "Analytics Dashboard":
        from ui.dashboard_page import render_analytics_dashboard
        render_analytics_dashboard()
        
    elif selected_view == "ATS Engineering":
        from ui.ats_page import render_ats_page
        render_ats_page()
        
    elif selected_view == "Semantic JD Match":
        try:
            import asyncio
            from ui.jd_match_page import render_jd_match_page
            asyncio.run(render_jd_match_page())
        except Exception as e:
            st.error(f"Failed to compile matching interface context maps: {str(e)}")
            
    elif selected_view == "Talent Roadmap":
        try:
            from ui.career_page import render_career_page
            render_career_page()
        except Exception as e:
            st.error(f"Failed to initialize talent intelligence roadmap parameters: {str(e)}")
        
    elif selected_view == "Conversational RAG":
        try:
            from ui.chat_page import render_chat_page
            # FIXED: Removed async thread wrappers to pass requests synchronously to the UI frame
            render_chat_page() 
        except Exception as e:
            st.error(f"Failed to connect conversational retrieval lanes: {str(e)}")
            
    elif selected_view == "Report Center":
        try:
            from ui.report_page import render_report_page
            render_report_page()
        except Exception as e:
            st.error(f"Failed to load document compilation metrics: {str(e)}")

if __name__ == "__main__":
    main()