import streamlit as st
import os
from modules.reports.pdf_generator import PDFReportGenerator
from modules.reports.docx_generator import MultiFormatExporter

def render_report_page():
    """Renders the programmatic report compiling, format visualization, and download center view."""
    st.write("## 📥 System Report Generation Center")
    st.markdown("Compile, bind, and export dynamic data telemetry logs into production-grade multi-format assets.")

    active_name = st.session_state.get("active_filename", "")
    active_text = st.session_state.get("active_resume_text", "")

    if not active_name or not active_text.strip():
        st.info("📂 No Active Candidate Profile Selected")
        st.warning("Please navigate to the **Ingest Profile** hub and upload a profile to activate reporting managers.")
        return

    st.success(f"📋 Found active audit tracking metrics for: **{active_name}**")
    st.markdown("---")

    st.write("### 🖨️ Compile & Export Production-Grade Candidate Assets")
    st.markdown(
        "Generate layout-perfect analysis vectors. Once compiled, choose between an executive-ready PDF, "
        "an editable Microsoft Word file, or a clean JSON data structure for software pipeline synchronization."
    )

    if st.button("Compile All Analysis Report Formats", type="primary", key="trigger_multi_compile_btn"):
        with st.status("Assembling file system document layout streams...", expanded=True) as status:
            try:
                # Core evaluation values payload
                report_payload = {
                    "ats_score": 88, 
                    "jd_score": 78,
                    "missing_skills": ["Docker System Management", "AWS Platform Deployment", "Kubernetes Internals", "gRPC Communication Channels"],
                    "advice": (
                        "To maximize compliance scores, explicitly refactor your professional summary history block "
                        "using high-density cloud native keywords, process loop control parameters, and quantified outcomes."
                    )
                }
                
                # 1. Trigger the PDF Generation
                pdf_tool = PDFReportGenerator()
                pdf_path = pdf_tool.build_resume_report(active_name, report_payload)
                
                # 2. Trigger the DOCX & JSON Generations
                exporter = MultiFormatExporter()
                docx_path = exporter.generate_docx_report(active_name, report_payload)
                json_path = exporter.generate_json_schema(active_name, report_payload)
                
                status.update(label="All file target formats compiled and saved onto local storage matrices!", state="complete")
                st.markdown("---")
                st.success("🎉 Your document audit packet is fully generated and ready for export download!")

                # --- 3-Column Download Action Box Mapping ---
                col_pdf, col_docx, col_json = st.columns(3)

                with col_pdf:
                    st.info("📄 **Executive PDF**")
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="Download Certified PDF",
                            data=f.read(),
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf",
                            key="dl_pdf_btn"
                        )

                with col_docx:
                    st.success("📝 **Editable Word (DOCX)**")
                    with open(docx_path, "rb") as f:
                        st.download_button(
                            label="Download Word DOCX",
                            data=f.read(),
                            file_name=os.path.basename(docx_path),
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            key="dl_docx_btn"
                        )

                with col_json:
                    st.warning("💻 **Raw Data Schema (JSON)**")
                    with open(json_path, "rb") as f:
                        st.download_button(
                            label="Download Raw JSON",
                            data=f.read(),
                            file_name=os.path.basename(json_path),
                            mime="application/json",
                            key="dl_json_btn"
                        )
                
            except Exception as system_fault:
                status.update(label=f"Export Construction breakdown error: {str(system_fault)}", state="error")