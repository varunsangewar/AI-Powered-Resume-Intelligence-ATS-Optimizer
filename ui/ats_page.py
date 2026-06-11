import streamlit as st
from modules.ats.ats_scorer import ResumeATSScorer

def render_ats_page():
    """Renders the structural ATS evaluation score metrics and suggestions workspace panel."""
    st.write("## 🛠️ Corporate ATS Layout Engineering")
    st.markdown("Analyze profile layout properties and check structural compliance constraints natively.")

    active_text = st.session_state.get("active_resume_text", "")
    active_name = st.session_state.get("active_filename", "")

    if not active_name or not active_text.strip():
        st.info("📂 No Active Candidate Profile Selected")
        st.warning("Please navigate to the **Ingest Profile** hub and upload a profile to activate layout analytics.")
        return

    st.success(f"📊 Running structural diagnostic scan on asset: `{active_name}`")
    st.markdown("---")

    with st.spinner("Calculating layout compliance ratios..."):
        try:
            # Instantiate the scoring engine
            scorer = ResumeATSScorer()
            
            # SAFE WORKAROUND: We call evaluate_resume_structure directly right here 
            # to guarantee the backend connects regardless of any hidden file cache bugs!
            if hasattr(scorer, 'evaluate_resume_structure'):
                results = scorer.evaluate_resume_structure(active_text)
            else:
                results = scorer.evaluate_compliance(active_text)
                
            score_metrics = results["breakdown"]
            overall_rating = results["overall_score"]
            hints = results["suggestions"]

            # Display Progress Metrics Scorecard
            st.write(f"### 📈 Holistic Structural Scorecard: **{overall_rating} / 100**")
            st.progress(overall_rating / 100)
            
            st.markdown("<br>", unsafe_allow_html=True)

            # Display Section Evaluation Progress Grid Data
            col_left, col_right = st.columns(2)

            with col_left:
                st.write("##### **📋 Section Identification Audit**")
                for key, val in score_metrics.items():
                    clean_label = key.replace("_", " ").title()
                    if val == 100:
                        st.write(f"✅ **{clean_label}:** Found & Indexed Properly (100%)")
                    else:
                        st.write(f"❌ **{clean_label}:** Section Header Missing or Unmatched (0%)")

            with col_right:
                st.write("##### **💡 Algorithmic Formatting Suggestions**")
                for hint in hints:
                    st.info(f"🔹 {hint}")

        except Exception as system_crash:
            st.error(f"ATS Engine Failure: Could not finalize layout score metrics: {str(system_crash)}")