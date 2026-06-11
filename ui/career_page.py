import streamlit as st
from modules.ai.career_advisor import CareerIntelligenceEngine

def render_career_page():
    """Renders the AI-powered Talent Roadmap and Career Intelligence workspace."""
    st.write("## 🗺️ AI Talent Roadmap & Career Intelligence")
    st.markdown("Algorithmic career pathing dynamically generated based on your extracted resume competencies.")
    
    active_text = st.session_state.get("active_resume_text", "")
    active_name = st.session_state.get("active_filename", "")

    if not active_name or not active_text.strip():
        st.warning("Please navigate to the **Ingest Profile** hub and upload a resume to generate your strategic roadmap.")
        return

    st.success(f"🎯 Ready to synthesize dynamic career trajectories for: `{active_name}`")
    st.markdown("---")

    # Wrap the execution in a manual trigger to save API tokens until the user explicitly requests it
    if st.button("Generate Strategic Talent Roadmap", type="primary"):
        with st.spinner("Analyzing competencies and querying Groq LLM trajectory matrices..."):
            try:
                # Call the AI Engine natively
                advisor = CareerIntelligenceEngine()
                roadmap_data = advisor.generate_career_roadmap(active_text)

                # Build the beautiful UI cards based on the dynamic JSON output
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("### 💼 Recommended Target Roles")
                    for role in roadmap_data.get("recommended_roles", []):
                        st.info(f"🚀 **{role}**")
                        
                    st.write("### 📜 Certification Targets")
                    for cert in roadmap_data.get("certification_targets", []):
                        st.warning(f"🏅 **{cert}**")

                with col2:
                    st.write("### 💻 Critical Portfolio Projects")
                    for proj in roadmap_data.get("critical_project_ideas", []):
                        st.success(f"⚡ **{proj}**")
                        
            except Exception as e:
                st.error(f"Failed to compile dynamic roadmap: {str(e)}")