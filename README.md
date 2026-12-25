# PlacementPilot — AI-Powered Job & Skill Gap Analyzer

A local Streamlit web application that compares a student's resume with a target job description, estimates skill overlap, identifies missing skills, suggests next steps, and tracks job applications.

## Features
- Upload resume as PDF, DOCX or TXT, or paste resume text.
- Paste a job description and specify a target role.
- Detect skills using a curated dictionary with common aliases.
- Display an estimated match score, matched skills and missing skills.
- Generate an action plan and download a text report.
- Track applications through Applied, Screening, Interview, Offer and Rejected.
- Store job tracker entries locally in `data/applications.json`.

## Requirements
- Windows 10/11, macOS or Linux
- Python 3.10 or newer
- VS Code (recommended)

## Run in VS Code (Windows)
1. Extract `PlacementPilot.zip`.
2. Open the extracted `PlacementPilot` folder in VS Code.
3. Open Terminal → New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the terminal and retry:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

6. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Start the app:

   ```powershell
   python -m streamlit run app.py
   ```

8. Streamlit will open the app in your browser, usually at `http://localhost:8501`.

## Run on macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

## Suggested demo
1. Open **Analyze Resume**.
2. Upload a text-based resume PDF/DOCX or paste resume text.
3. Paste a job description for e.g. Python Developer Intern.
4. Click **Analyze my resume**.
5. Review the score, matched skills, missing skills and recommendations.
6. Download the report.
7. Open **Job Tracker** to add a sample application.

## Project structure
```text
PlacementPilot/
├── app.py
├── analyzer.py
├── tracker.py
├── requirements.txt
├── README.md
└── data/
    └── applications.json
```

## How the score works
The starter version uses transparent keyword and alias matching. It calculates:

`Match Score = (Matched detected job skills / Total detected job skills) × 100`

If no skills are detected in the job description, the score is 0 and the app indicates that no skills were found. The score is an estimate, not a prediction of selection or hiring success.

## Important notes
- This version runs locally and does not require an API key or internet connection after dependencies are installed.
- Uploaded resume text is processed in the current Streamlit session; it is not sent to a third-party AI service.
- Job tracker records are stored locally in `data/applications.json`.
- Scanned PDFs that contain only images may not yield text. Use a text-based PDF or paste the resume text.
- Skill detection is based on a starter skill dictionary. Extend `SKILLS` in `analyzer.py` to add domain-specific skills.
- Do not add skills to your resume unless you genuinely possess them.

## Future upgrades
- Semantic matching with sentence embeddings.
- Optional LLM feedback with user-provided API key.
- Resume section and ATS formatting checks.
- User login and database-backed application tracking.
- PDF report export and deployment.
