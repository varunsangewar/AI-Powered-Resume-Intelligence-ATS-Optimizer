# Resume Analyzer

## Overview and features
Dashboard with four pages: overview and report download, job match with learning suggestions, RAG questions over resume and career guide, data and model charts with confusion matrix.

## Technologies and dependencies
Python; streamlit, scikit-learn, pandas, matplotlib, pypdf, python-docx, requests, joblib (pytest for tests: run python -m pytest).

## Folder structure
app.py, core.py (text, skills, RAG), train.py, data/, tests/, requirements.txt

## Problem statement
Freshers often do not know whether a resume has the basic sections, which job skills are missing, or how to find facts in it quickly.

## Installation and run (Python 3.10+)
    python -m venv venv
    venv\Scripts\activate        (Linux/Mac: source venv/bin/activate)
    pip install -r requirements.txt
    python train.py
    streamlit run app.py
Optional: copy .env.example to .env and add a Groq API key for written answers.

## Data science workflow
1. Loading: data/resumes.csv has 5,000 real resumes sampled from 8 IT categories.
2. Cleaning: HTML and duplicates removed, text capped at 6,000 characters, symbols and links removed.
3. EDA: class imbalance, words per resume and sample rows (see "Data and model").
4. Features: TF-IDF, 5,000 words. Job title phrases are removed to reduce label leakage.
5. Training: stratified 80/20 split, 5-fold cross-validation, balanced class weights.
6. Evaluation: accuracy, macro F1, per-category precision and recall, confusion matrix, majority-class baseline.

## Machine learning results
Baseline 21.3% accuracy. Logistic Regression: CV F1 0.847, test accuracy 84.7%, test F1 0.845 (selected). Linear SVM 83.4%, Random Forest 83.3%, Naive Bayes 77.7%. Small differences between library versions can change which close model wins.

## RAG workflow
Extract text -> chunk by resume section -> list questions go to the matching section, skill-gap questions compare with the target role, everything else uses TF-IDF cosine similarity -> Groq (if a key is set) writes the answer from those chunks only. Offline answers are rules and quotes, not generated text. With a key, the retrieved resume text is sent to Groq.

## Data source
Sampled from github.com/florex/resume_corpus (Jiechieu and Tsopze, Neural Computing and Applications, 2020). Labels were simplified here from each resume's first listed occupation. Its README states no licence, so check before redistributing the data.

## Limitations
- Only 8 IT categories. No Data Scientist or Data Analyst class.
- Labels are rule-based, so some are noisy.
- TF-IDF matches words, not meaning; synonyms can be missed.
- Skills come from a fixed list. ATS checks are simple rules, not a real ATS score.
- Scanned PDFs are not supported.

## Future improvements
Add data-role resumes, use sentence embeddings, tune hyperparameters.
