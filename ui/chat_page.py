import streamlit as st
from modules.rag.chat_engine import ResumeChatEngine
from modules.ai.resume_rewriter import AIResumeRewriterEngine

def render_chat_page():
    """Renders the synchronized, context-aware Conversational RAG interface alongside the AI rewriter."""
    st.write("## 💬 RAG Career Assistant & Optimization Copilot")
    st.markdown("Query candidate data metrics or rewrite profile sections using live AI model pipelines.")

    active_text = st.session_state.get("active_resume_text", "")
    active_name = st.session_state.get("active_filename", "")

    if not active_name or not active_text.strip():
        st.info("📂 No Active Candidate Profile Selected")
        st.warning("Please navigate to the **Ingest Profile** hub and upload a resume to activate conversational layers.")
        return

    # Partitioning the view: Left column handles RAG Chat, Right column handles Rewriter Tooling
    col_rag, col_rewrite = st.columns([1, 1])

    with col_rag:
        st.write("### 🤖 Chat with Profile Context")
        st.caption(f"Context maps locked onto: `{active_name}`")

        # Initialize session state tracking loops safely
        if "chat_history_log" not in st.session_state:
            st.session_state["chat_history_log"] = []

        # Render ongoing message blocks natively
        for message in st.session_state["chat_history_log"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Capture interactive user questions
        user_query = st.chat_input("Ask a question about this resume (e.g., Summarize achievements)...")

        if user_query:
            with st.chat_message("user"):
                st.markdown(user_query)
            st.session_state["chat_history_log"].append({"role": "user", "content": user_query})

            with st.chat_message("assistant"):
                with st.spinner("Retrieving relevant document segments..."):
                    try:
                        # Call the synchronous backend helper cleanly without 'await'
                        chat_engine = ResumeChatEngine()
                        response = chat_engine.answer_question(user_query, active_text)
                        st.markdown(response)
                        st.session_state["chat_history_log"].append({"role": "assistant", "content": response})
                        st.rerun() # Forces page elements to redraw chat bubbles cleanly
                    except Exception as chat_fault:
                        st.error(f"Retrieval communication failure: {str(chat_fault)}")

    with col_rewrite:
        st.write("### ✍️ Performance Action-Verb Rewriter")
        st.caption("Transform simple sentences into impact-driven corporate metrics.")

        target_input = st.text_area(
            "Paste a Project Bullet Point or Summary description line:",
            placeholder="Example: I worked on the backend chat platform and added some features.",
            height=120,
            key="rewriter_text_input_area"
        )

        refinement_strategy = st.selectbox(
            "Select Optimization Objective Target:",
            ["Inject Strong Action Verbs", "Maximize Quantitative Metrics", "ATS Keyword Optimization Layer", "Executive Professional Summary Focus"],
            key="rewriter_focus_dropdown"
        )

        if st.button("Spearhead AI Enhancement Optimization", type="primary", key="trigger_rewriter_btn"):
            if not target_input.strip():
                st.warning("Please type or paste an explicit text statement block to optimize.")
            else:
                with st.status("Refining statement layout grids...", expanded=True) as status:
                    try:
                        rewriter_tool = AIResumeRewriterEngine()
                        optimized_result = rewriter_tool.optimize_text_block(target_input, refinement_strategy)
                        
                        status.update(label="Text structural tuning complete!", state="complete")
                        
                        st.markdown("##### **🚀 ATS-Optimized Revision Output:**")
                        st.info(optimized_result)
                        st.caption("💡 Copy this refined block statement directly back into your master layout document source.")
                    except Exception as rewrite_fault:
                        status.update(label=f"Optimization breakdown: {str(rewrite_fault)}", state="error")