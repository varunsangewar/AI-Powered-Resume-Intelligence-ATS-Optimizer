# Resume Analyzer: Run Guide

## Requirements
- Python 3.10 or newer (on Windows, tick "Add Python to PATH" during installation)
- Internet connection for installation and online answers

## 1. Open the project
Extract the ZIP, then open a terminal in the folder that contains app.py.

## 2. Setup (first time only)

Windows:

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe train.py

Mac / Linux:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python train.py

Training can take several minutes. Wait for "Saved: ...".

## 3. Run

Windows:

    .venv\Scripts\python.exe -m streamlit run app.py

Mac / Linux:

    .venv/bin/python -m streamlit run app.py

Open http://localhost:8501 if the browser does not open. Press Ctrl+C to stop.

## 4. Online answers (optional)
1. Create your own free key at https://console.groq.com/keys
2. Create a file named .env (not .env.txt) next to app.py with:

       GROQ_API_KEY=your_key_here
       GROQ_MODEL=openai/gpt-oss-20b

3. Restart the app. Parts of the uploaded resume are then sent to Groq.
   Without a key, the app works in offline mode.

## Troubleshooting
- "python not recognized": on Windows, use py instead of python in the first command.
- Very slow or stuck: move the project out of OneDrive.
- "Unable to create process": the folder was moved after setup. Delete .venv and repeat step 2.