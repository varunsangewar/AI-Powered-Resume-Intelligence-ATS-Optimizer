# 🧬 AI-Powered Resume Intelligence & ATS Optimizer

![Python](https://img.shields.io/badge/Python-3.12%2B-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Llama 3.3](https://img.shields.io/badge/Meta_Llama_3.3-0466C8?style=for-the-badge)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6B6B?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

An enterprise-grade, full-stack AI platform designed to ingest, analyze, and optimize resumes against corporate Applicant Tracking Systems (ATS). This platform leverages Retrieval-Augmented Generation (RAG), vector semantics, and advanced LLM prompt engineering to deliver comprehensive career intelligence, real-time resume rewriting, and pixel-perfect PDF reporting.

---

## 🔥 Core Platform Features

* **🔐 Multi-User Authentication & Sandboxing:** Secure SQLite-backed user sessions with isolated historical data tracking.
* **📄 Advanced Multi-Format Ingestion:** Real-time, non-blocking asynchronous parsing of PDF and DOCX files using `PyMuPDF` and `python-docx` with strict error handling.
* **📊 Dynamic ATS Telemetry Dashboard:** High-fidelity `Plotly` radial gauges and custom CSS scorecards tracking keyword densities and structural compliance.
* **🧠 Semantic JD Matching Engine:** Computes exact cosine similarity between resumes and job descriptions using local `HuggingFace` embeddings (`all-MiniLM-L6-v2`).
* **🤖 Conversational RAG Assistant:** Chat directly with your resume. Powered by `ChromaDB` vector storage and Meta's `Llama 3.3` via the Groq API.
* **✍️ Action-Verb AI Rewriter:** Thread-safe, synchronous LLM bypass engine that transforms weak bullet points into high-impact, metrics-driven professional achievements.
* **🗺️ Strategic Talent Roadmap:** Algorithmic JSON-enforced generation of career trajectories, modern certification targets, and portfolio project blueprints.
* **📥 Automated Export Matrix:** One-click compilation of certified PDF audit reports programmed natively via `ReportLab`.

---

## 🛠️ Complete Tech Stack

| Domain | Technologies Used |
| :--- | :--- |
| **Frontend UI** | Streamlit, Plotly, HTML/CSS Injectors |
| **Backend Core** | Python 3.12, Pandas, NumPy |
| **AI & LLM Layer** | Groq API (Llama-3.3-70b-versatile / Llama-3.1-8b-instant) |
| **RAG Architecture** | LangChain, ChromaDB, HuggingFace Sentence Transformers |
| **Document Processing** | PyMuPDF (`fitz`), `python-docx`, Text/Regex Sanitizers |
| **Database & Export** | SQLite, `hashlib`, ReportLab |

---

## 🚀 Local Installation & Setup

**1. Clone the Repository**
```bash
git clone [https://github.com/varunsangewar/AI-Powered-Resume-Intelligence-ATS-Optimizer.git](https://github.com/varunsangewar/AI-Powered-Resume-Intelligence-ATS-Optimizer.git)
cd AI-Powered-Resume-Intelligence-ATS-Optimizer