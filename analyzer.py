import io
import re
from collections import OrderedDict

SKILLS = OrderedDict({
    "Python": [r"\bpython\b"],
    "Java": [r"\bjava\b"],
    "C++": [r"\bc\+\+\b", r"\bcpp\b"],
    "C": [r"\bc language\b", r"\blanguage c\b"],
    "JavaScript": [r"\bjavascript\b", r"\bjs\b"],
    "TypeScript": [r"\btypescript\b"],
    "SQL": [r"\bsql\b", r"\bmysql\b", r"\bpostgresql\b", r"\bsqlite\b"],
    "HTML": [r"\bhtml5?\b"],
    "CSS": [r"\bcss3?\b"],
    "React": [r"\breact(?:\.js)?\b"],
    "Next.js": [r"\bnext\.?js\b"],
    "Node.js": [r"\bnode\.?js\b"],
    "Express.js": [r"\bexpress(?:\.js)?\b"],
    "Django": [r"\bdjango\b"],
    "Flask": [r"\bflask\b"],
    "Streamlit": [r"\bstreamlit\b"],
    "Machine Learning": [r"\bmachine learning\b", r"\bml\b"],
    "Deep Learning": [r"\bdeep learning\b"],
    "NLP": [r"\bnlp\b", r"\bnatural language processing\b"],
    "Generative AI": [r"\bgenerative ai\b", r"\bgenai\b", r"\bllm?s?\b"],
    "TensorFlow": [r"\btensorflow\b"],
    "PyTorch": [r"\bpytorch\b"],
    "Scikit-learn": [r"\bscikit.learn\b", r"\bsklearn\b"],
    "Pandas": [r"\bpandas\b"],
    "NumPy": [r"\bnumpy\b"],
    "Data Analysis": [r"\bdata analysis\b", r"\banalytical skills\b"],
    "Data Visualization": [r"\bdata visualization\b", r"\bmatplotlib\b", r"\bseaborn\b", r"\bpower bi\b", r"\btableau\b"],
    "Excel": [r"\bexcel\b", r"\bspreadsheets?\b"],
    "Power BI": [r"\bpower bi\b"],
    "Tableau": [r"\btableau\b"],
    "MongoDB": [r"\bmongodb\b"],
    "PostgreSQL": [r"\bpostgresql\b"],
    "Firebase": [r"\bfirebase\b"],
    "Git": [r"\bgit\b"],
    "GitHub": [r"\bgithub\b"],
    "Docker": [r"\bdocker\b"],
    "Kubernetes": [r"\bkubernetes\b", r"\bk8s\b"],
    "AWS": [r"\baws\b", r"\bamazon web services\b"],
    "Azure": [r"\bazure\b"],
    "Google Cloud": [r"\bgoogle cloud\b", r"\bgcp\b"],
    "Linux": [r"\blinux\b"],
    "REST API": [r"\brest(?:ful)? api?s?\b"],
    "Postman": [r"\bpostman\b"],
    "OOP": [r"\boop\b", r"\bobject.oriented programming\b"],
    "Data Structures": [r"\bdata structures?\b", r"\bdsa\b"],
    "Algorithms": [r"\balgorithms?\b"],
    "Problem Solving": [r"\bproblem.solving\b"],
    "Communication": [r"\bcommunication\b", r"\bverbal skills\b"],
    "Teamwork": [r"\bteamwork\b", r"\bcollaboration\b"],
    "Agile": [r"\bagile\b", r"\bscrum\b"],
    "Testing": [r"\bsoftware testing\b", r"\btesting\b", r"\bpytest\b", r"\bunit testing\b"],
    "Cybersecurity": [r"\bcybersecurity\b", r"\binformation security\b"],
    "Networking": [r"\bcomputer networks?\b", r"\bnetworking\b"],
})

def detect_skills(text):
    normalized = (text or "").lower()
    found = []
    for skill, patterns in SKILLS.items():
        if any(re.search(pattern, normalized, flags=re.IGNORECASE) for pattern in patterns):
            found.append(skill)
    return found

def extract_text_from_upload(uploaded_file):
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()
    if name.endswith(".txt"):
        return raw.decode("utf-8", errors="ignore")
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError("PDF could not be read. Try exporting it as a text-based PDF or paste the resume text.") from exc
    if name.endswith(".docx"):
        try:
            from docx import Document
            doc = Document(io.BytesIO(raw))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.append(" | ".join(cell.text for cell in row.cells))
            return "\n".join(parts)
        except Exception as exc:
            raise ValueError("DOCX could not be read. Please check that it is a valid Word document.") from exc
    raise ValueError("Unsupported file type.")

def analyze_resume(resume_text, job_description, job_title):
    resume_skills = detect_skills(resume_text)
    job_skills = detect_skills(job_description)
    matched = [s for s in job_skills if s in resume_skills]
    missing = [s for s in job_skills if s not in resume_skills]
    score = round((len(matched) / len(job_skills)) * 100) if job_skills else 0

    recommendations = []
    if missing:
        recommendations.append("Prioritize learning and practicing: " + ", ".join(missing[:6]) + ". Add these to your resume only after you have real practice or project evidence.")
    else:
        recommendations.append("Your detected skills cover the skills found in this job description. Strengthen the proof with measurable project outcomes.")
    if "Git" not in resume_skills and "GitHub" not in resume_skills:
        recommendations.append("Publish at least one well-documented project on GitHub and show your Git workflow.")
    if not re.search(r"\b(project|built|developed|implemented|created)\b", resume_text, re.I):
        recommendations.append("Add a Projects section with the problem, your contribution, technology stack, and result.")
    if len(resume_text.split()) < 180:
        recommendations.append("Your resume text looks brief. Add relevant coursework, project details, internship work, and measurable achievements where applicable.")
    recommendations.append(f"Tailor the resume headline and summary for the target role: {job_title}. Keep every claim accurate and be ready to explain it in an interview.")
    return {
        "job_title": job_title,
        "match_score": score,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_word_count": len(resume_text.split()),
        "resume_text": resume_text,
        "recommendations": recommendations,
    }

def build_report_text(result):
    lines = [
        "PLACEMENTPILOT — RESUME & JOB MATCH REPORT",
        "=" * 48,
        f"Target role: {result['job_title']}",
        f"Estimated match score: {result['match_score']}%",
        f"Resume word count: {result['resume_word_count']}",
        "",
        "MATCHED SKILLS:",
        ", ".join(result["matched_skills"]) or "None detected",
        "",
        "SKILLS TO BUILD:",
        ", ".join(result["missing_skills"]) or "None detected",
        "",
        "RECOMMENDATIONS:",
    ]
    lines.extend(f"{i}. {item}" for i,item in enumerate(result["recommendations"],1))
    lines += ["", "Note: This score is based on detected keywords and is not a hiring decision."]
    return "\n".join(lines)
