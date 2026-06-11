import streamlit as st
import os
import fitz  # PyMuPDF for real PDF extraction
import docx  # python-docx for real DOCX extraction
import io
from database.db_manager import DatabaseManager
from utils.validators import ExecutionValidator
from modules.ats.ats_scorer import ResumeATSScorer

def render_upload_interface():
    """Renders the hardened, multi-format secure profile uploader dashboard area."""
    st.write("## 📥 Core Document Ingestion & Verification Hub")
    st.markdown("Upload candidate profiles and initialize target evaluation parameters with embedded error-handling guards.")
    
    # --- UPGRADED MEMORY WIPE SWITCH ---
    if st.button("🗑️ Clear Active Session Memory", type="secondary"):
        st.session_state["active_resume_text"] = ""
        st.session_state["active_filename"] = None
        st.session_state["active_jd_text"] = ""
        
        # 🚨 CRITICAL FIX: Force the drag-and-drop widget to empty itself!
        if "master_resume_file_uploader_widget" in st.session_state:
            del st.session_state["master_resume_file_uploader_widget"]
            
        st.success("🧹 Session memory and file uploader wiped completely clean! Ready for a new candidate.")
        st.rerun()
        
    st.markdown("---")

    db = DatabaseManager()
    user_id = st.session_state.get("authenticated_user_id")

    col_file_zone, col_jd_zone = st.columns([1, 1])

    with col_file_zone:
        st.markdown("#### 📂 Step 1: Parse Candidate Profile")
        uploaded_file = st.file_uploader(
            "Drag and drop profile formats here (PDF or DOCX):",
            type=["pdf", "docx"],
            key="master_resume_file_uploader_widget"
        )

        if uploaded_file is not None:
            # Prevent 0-byte ghost files from crashing the backend
            if uploaded_file.size == 0:
                st.error("🚨 Ingestion Blocked: The uploaded file asset is corrupted or contains 0 bytes of content data.")
            else:
                try:
                    file_extension = os.path.splitext(uploaded_file.name)[1].lower()
                    raw_extracted_text = ""
                    file_bytes = uploaded_file.read()

                    with st.spinner("Extracting multi-layer token characters safely..."):
                        # --- REAL DYNAMIC FILE PARSING ---
                        if file_extension == ".pdf":
                            doc_pdf = fitz.open(stream=file_bytes, filetype="pdf")
                            raw_extracted_text = "\n".join([page.get_text() for page in doc_pdf])
                        elif file_extension == ".docx":
                            doc_word = docx.Document(io.BytesIO(file_bytes))
                            raw_extracted_text = "\n".join([paragraph.text for paragraph in doc_word.paragraphs])
                        else:
                            raw_extracted_text = file_bytes.decode("utf-8", errors="ignore")

                    # Run our validation checklist check
                    is_valid, validation_msg = ExecutionValidator.validate_resume_text_content(raw_extracted_text)

                    if not is_valid:
                        st.error(validation_msg)
                    else:
                        # 🚨 THE FIX: Check if we already processed this file to prevent infinite loops
                        if st.session_state.get("active_filename") != uploaded_file.name:
                            
                            # OVERWRITE THE SESSION STATE WITH THE NEW FILE
                            st.session_state["active_resume_text"] = raw_extracted_text
                            st.session_state["active_filename"] = uploaded_file.name
                            
                            # Dynamically calculate the REAL ATS score for the database log
                            scorer = ResumeATSScorer()
                            real_score = scorer.evaluate_resume_structure(raw_extracted_text).get("overall_score", 0)
                            
                            db.log_resume_ingestion(user_id, uploaded_file.name, raw_extracted_text, real_score)
                            
                            # ✨ THE MAGIC TRICK: Force the UI to instantly redraw the sidebar!
                            st.rerun() 
                        else:
                            st.success(f"✅ Profile '{uploaded_file.name}' parsed and synchronized!")

                except Exception as crash_err:
                    st.error(f"🚨 Engine Processing Failure: {str(crash_err)}")

        st.markdown("---")
        st.markdown("🔍 **Your Tracked Profile Upload History Records:**")
        past_records = db.get_user_resume_history(user_id)
        if past_records:
            for rec in past_records[:3]:
                st.caption(f"🕒 Indexed: `{rec['filename']}` | Baseline Score: **{rec['ats_score']}/100**")
        else:
            st.caption("No historical records found for this active user account.")

    with col_jd_zone:
        st.markdown("#### 🎯 Step 2: Configure Job Specification Targets")
        pasted_jd = st.text_area(
            "Paste target operational job role parameters here:",
            placeholder="Paste technical requirements text context...",
            height=200,
            key="master_jd_paste_input_block"
        )

        if st.button("Synchronize Job Matrix Target", type="primary"):
            is_jd_valid, jd_msg = ExecutionValidator.validate_job_description_payload(pasted_jd)
            if not is_jd_valid:
                st.error(jd_msg)
            else:
                st.session_state["active_jd_text"] = pasted_jd
                st.success("🎯 Job Specification parameters successfully synchronized into active workspace memory tracking maps!")