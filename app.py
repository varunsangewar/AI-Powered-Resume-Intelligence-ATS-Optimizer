import json
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Resume Analyzer", layout="wide")

with st.spinner("Loading libraries. The first run can take a few minutes..."):
    import joblib
    import pandas as pd

    import core
    import train


@st.cache_resource
def load_model():
    if not os.path.exists("model.joblib"):
        train.main()
    return joblib.load("model.joblib")


model = load_model()
with open("metrics.json") as f:
    metrics = json.load(f)

st.sidebar.title("Resume Analyzer")
page = st.sidebar.radio("Page", ["Overview", "Job match", "Ask (RAG)", "Data and model"])
file = st.sidebar.file_uploader("Resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])
resume = ""
if file:
    try:
        resume = core.read_resume(file.name, file.getvalue())
    except Exception as error:
        st.sidebar.error(f"Could not read this file. {error}")

st.header(page)
if page != "Data and model" and not resume:
    st.info("Upload a resume in the sidebar to begin.")

elif page == "Overview":
    skills, checks = core.find_skills(resume), core.ats_checks(resume)
    category = model.predict([train.prepare(resume)])[0]
    a, b, c = st.columns(3)
    a.metric("Closest category", category)
    b.metric("ATS checks passed", f"{sum(checks.values())}/{len(checks)}")
    c.metric("Skills found", len(skills))
    st.caption("The model knows only 8 IT roles (no data roles), so treat the category as a rough guide.")
    left, right = st.columns(2)
    left.subheader("ATS checklist")
    left.dataframe(pd.DataFrame({"Check": checks.keys(),
                   "Result": ["Pass" if v else "Fix" for v in checks.values()]}), hide_index=True)
    right.subheader("Skills")
    right.write(", ".join(skills) or "None found")
    report = (f"Resume report\n\nCategory: {category}\nSkills: {', '.join(skills)}\n\n"
              + "\n".join(f"{k}: {'Pass' if v else 'Fix'}" for k, v in checks.items()))
    st.download_button("Download report", report, "resume_report.txt")

elif page == "Job match":
    job = st.text_area("Paste the job description", height=200)
    if job.strip():
        result = core.match_job(resume, job)
        total = len(result["matched"]) + len(result["missing"])
        a, b = st.columns(2)
        a.metric("Skill coverage", f"{len(result['matched'])}/{total}" if total else "No listed skills")
        b.metric("Text similarity (TF-IDF)", f"{result['similarity']:.0%}")
        st.write("**Matched:**", ", ".join(result["matched"]) or "None")
        st.write("**Missing:**", ", ".join(result["missing"]) or "None")

elif page == "Ask (RAG)":
    st.caption("Groq writes the answers from retrieved text." if os.getenv("GROQ_API_KEY")
               else "Offline mode. Add GROQ_API_KEY to a .env file for written answers.")
    role = st.selectbox("Target role (choose or type your own)", list(core.ROLES),
                        accept_new_options=True)
    question = st.text_input("Question", placeholder="What skills should I improve?")
    if question:
        with open("data/career_guide.txt", encoding="utf-8") as f:
            reply, sources = core.ask(question, resume, f.read(), role)
        st.markdown(reply)
        if sources:
            with st.expander("Sources used"):
                for item in sources:
                    st.caption(item["source"])
                    st.text(item["text"])

elif page == "Data and model":
    df = pd.read_csv("data/resumes.csv")
    df["words"] = df["text"].str.split().str.len()
    a, b, c = st.columns(3)
    a.metric("Resumes", len(df))
    b.metric("Categories", df["category"].nunique())
    c.metric("Selected model", metrics["best"])
    left, right = st.columns(2)
    left.subheader("Resumes per category")
    left.bar_chart(df["category"].value_counts(), horizontal=True)
    right.subheader("Average words per resume")
    right.bar_chart(df.groupby("category")["words"].mean(), horizontal=True)
    with st.expander("See sample rows from the dataset"):
        st.dataframe(df[["category", "text"]].sample(20, random_state=1), hide_index=True)
    st.subheader("Model comparison")
    st.dataframe(pd.DataFrame(metrics["results"]), hide_index=True)
    st.subheader("Results per category (selected model)")
    report = pd.DataFrame({k: metrics["report"][k] for k in metrics["labels"]}).T.round(2)
    st.dataframe(report)
    st.subheader("Confusion matrix (test data)")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.imshow(metrics["confusion"], cmap="Blues")
    labels = metrics["labels"]
    ax.set_xticks(range(len(labels)), labels, rotation=45, ha="right")
    ax.set_yticks(range(len(labels)), labels)
    for i, row in enumerate(metrics["confusion"]):
        for j, value in enumerate(row):
            ax.text(j, i, value, ha="center", va="center", color="white" if value > max(map(max, metrics["confusion"])) / 2 else "black")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    st.pyplot(fig, width="content")