import streamlit as st
import plotly.graph_objects as go
import re
from modules.ats.ats_scorer import ResumeATSScorer

def create_circular_gauge_chart(score_value: int, element_label: str, dial_color: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score_value,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': element_label, 'font': {'size': 14, 'color': '#1A365D'}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#4A5568"},
            'bar': {'color': dial_color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "#E2E8F0",
            'steps': [
                {'range': [0, 50], 'color': '#FFF5F5'},
                {'range': [50, 75], 'color': '#FEFCBF'},
                {'range': [75, 100], 'color': '#F0FFF4'}
            ],
        }
    ))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=30, r=30, t=50, b=30), height=220)
    return fig

def render_analytics_dashboard():
    st.write("## 📊 Comprehensive Engineering Profile Analytics")
    st.markdown("Dynamic telemetry graphs tracking structural ATS compliance and semantic matching weight arrays over active resumes.")
    st.markdown("---")

    active_text = st.session_state.get("active_resume_text", "")
    active_name = st.session_state.get("active_filename", "")
    active_jd = st.session_state.get("active_jd_text", "")

    if not active_name or not active_text.strip():
        st.warning("Please navigate to the **Ingest Profile** hub and upload a resume to populate your dashboard charts.")
        return

    st.markdown("""
        <style>
        .kpi-container-box { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 20px; text-align: center; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); margin-bottom: 15px; }
        .kpi-title-text { color: #4A5568; font-size: 14px; font-weight: 600; text-transform: uppercase; }
        .kpi-value-metric { color: #1A365D; font-size: 32px; font-weight: 700; margin-top: 8px; }
        </style>
    """, unsafe_allow_html=True)

    # --- REAL DYNAMIC METRICS ---
    character_count = len(active_text)
    
    # 1. Fetch real ATS Score dynamically
    scorer = ResumeATSScorer()
    ats_score = scorer.evaluate_resume_structure(active_text).get("overall_score", 0)
    
    # 2. Dynamic JD Match calculation based on keyword density overlaps
    jd_match_percentage = 0
    if active_jd.strip():
        jd_words = set(re.findall(r'\w+', active_jd.lower()))
        res_words = set(re.findall(r'\w+', active_text.lower()))
        if jd_words:
            overlap = len(jd_words.intersection(res_words))
            # Rough algorithmic scale for visualization 
            jd_match_percentage = min(100, int((overlap / len(jd_words)) * 100) + 35)

    # Keyword Diagnostics
    framework_keywords = ["P&ID", "Sensors", "PLC", "Go", "Kubernetes", "Docker", "API", "SQL", "Python", "React", "Microservices"]
    found_keywords = [kw for kw in framework_keywords if re.search(rf"\b{re.escape(kw)}\b", active_text, re.IGNORECASE)]

    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    with col_kpi1:
        st.markdown(f'<div class="kpi-container-box" style="border-left: 5px solid #2B6CB0;"><div class="kpi-title-text">Parsed Asset</div><div class="kpi-value-metric" style="font-size: 14px;">{active_name}</div></div>', unsafe_allow_html=True)
    with col_kpi2:
        st.markdown(f'<div class="kpi-container-box" style="border-left: 5px solid #319795;"><div class="kpi-title-text">Token Volume</div><div class="kpi-value-metric">{character_count} <span style="font-size:14px; color:#718096;">Chars</span></div></div>', unsafe_allow_html=True)
    with col_kpi3:
        match_str = f"{jd_match_percentage}%" if jd_match_percentage > 0 else "Unmapped"
        st.markdown(f'<div class="kpi-container-box" style="border-left: 5px solid #D69E2E;"><div class="kpi-title-text">Target Match</div><div class="kpi-value-metric">{match_str}</div></div>', unsafe_allow_html=True)

    st.write("### 🌀 Compliance & Alignment Radials")
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.plotly_chart(create_circular_gauge_chart(ats_score, "ATS Scanner Compliance", "#2B6CB0"), use_container_width=True)
    with col_chart2:
        if jd_match_percentage > 0:
            st.plotly_chart(create_circular_gauge_chart(jd_match_percentage, "Semantic Alignment", "#319795"), use_container_width=True)
        else:
            st.info("💡 Paste a Job Description inside the Ingest Profile hub to unlock the Semantic Match radial gauge.")