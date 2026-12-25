import re
import io
import json
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from analyzer import analyze_resume, extract_text_from_upload, build_report_text
from tracker import load_tracker, save_tracker

st.set_page_config(
    page_title="PlacementPilot | Career Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f5f7fc; }
[data-testid="stSidebar"] { background: #111a32; }
[data-testid="stSidebar"] * { color: #e9eefc !important; }
[data-testid="stSidebar"] .stRadio label { padding: 8px 10px; border-radius: 10px; }
.hero {
  background: linear-gradient(120deg,#111a32 0%,#253d73 58%,#7045c7 100%);
  border-radius: 22px; padding: 28px 30px; color: white; margin-bottom: 20px;
}
.hero h1 { font-family: Manrope; font-size: 32px; margin: 0 0 8px 0; color:white; }
.hero p { color:#dce5ff; font-size:15px; margin:0; }
.metric-card {
  background:white; border:1px solid #e8ebf3; border-radius:16px;
  padding:18px 20px; min-height:105px; box-shadow:0 4px 18px rgba(20,35,70,.04);
}
.metric-label { color:#69738a; font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:.7px; }
.metric-value { color:#17213c; font-family:Manrope; font-size:29px; font-weight:800; margin-top:6px; }
.metric-sub { color:#778198; font-size:12px; margin-top:2px; }
.panel { background:white; border:1px solid #e8ebf3; border-radius:16px; padding:20px; }
.small-muted { color:#778198; font-size:13px; }
.pill { display:inline-block; padding:5px 10px; border-radius:30px; font-size:12px; font-weight:700; margin:3px 4px 3px 0; }
.good { background:#e5f8ef; color:#087443; }
.missing { background:#fff0e9; color:#b34b20; }
.section-title { font-family:Manrope; color:#17213c; font-size:20px; font-weight:800; margin:5px 0 12px; }
div.stButton > button { border-radius:10px; font-weight:700; }
</style>
""", unsafe_allow_html=True)

if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "resume_name" not in st.session_state:
    st.session_state.resume_name = ""

with st.sidebar:
    st.markdown("## 🎯 PlacementPilot")
    st.caption("AI-inspired career intelligence")
    page = st.radio("WORKSPACE", ["Overview", "Analyze Resume", "Job Tracker", "How it works"], label_visibility="visible")
    st.markdown("---")
    st.markdown("**Your workspace**")
    st.caption("Local demo · No API key required")
    st.caption("Your uploaded resume is processed in this session.")

if page == "Overview":
    st.markdown("""
    <div class="hero">
      <h1>Turn your resume into your next opportunity.</h1>
      <p>Compare your profile with a job description, discover missing skills, and get a practical improvement plan.</p>
    </div>
    """, unsafe_allow_html=True)
    c1,c2,c3 = st.columns(3)
    for col, val, lab, sub in [
        (c1,"01","Upload your resume","PDF, DOCX or TXT"),
        (c2,"02","Paste a job description","Analyze role requirements"),
        (c3,"03","Get your skill-gap report","Match score + next steps"),
    ]:
        with col:
            st.markdown(f'<div class="metric-card"><div class="metric-label">{lab}</div><div class="metric-value">{val}</div><div class="metric-sub">{sub}</div></div>',unsafe_allow_html=True)
    st.write("")
    left,right = st.columns([1.15, .85])
    with left:
        st.markdown('<div class="panel"><div class="section-title">What PlacementPilot does</div><p>PlacementPilot helps students understand whether their resume communicates the skills a specific role is asking for.</p><ul><li>Extracts text from a resume file</li><li>Finds relevant technical and professional skills</li><li>Compares resume skills with job requirements</li><li>Highlights strengths and missing skills</li><li>Suggests practical resume and learning improvements</li></ul></div>',unsafe_allow_html=True)
    with right:
        st.markdown('<div class="panel"><div class="section-title">Built for placement preparation</div><p>Use it before applying, before a mock interview, or while tailoring your resume for a particular role.</p><p class="small-muted">Tip: Use a complete job description for a more meaningful comparison. The score is an estimate, not a hiring decision.</p></div>',unsafe_allow_html=True)
    if st.button("Start analyzing a resume →", type="primary"):
        st.session_state.analysis = None
        st.rerun()

elif page == "Analyze Resume":
    st.markdown('<div class="hero"><h1>Resume & Job Match Analyzer</h1><p>Upload a resume and compare it with the job you want.</p></div>',unsafe_allow_html=True)
    col1,col2 = st.columns([.95,1.05], gap="large")
    with col1:
        st.markdown('<div class="section-title">1. Upload your resume</div>',unsafe_allow_html=True)
        uploaded = st.file_uploader("Choose PDF, DOCX or TXT", type=["pdf","docx","txt"])
        pasted_resume = st.text_area("Or paste resume text", height=180, placeholder="Paste your resume text here...")
        st.markdown('<div class="small-muted">Supported formats: PDF, DOCX, TXT. Scanned/image-only PDFs may not contain extractable text.</div>',unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="section-title">2. Add target job description</div>',unsafe_allow_html=True)
        job_title = st.text_input("Target role", placeholder="e.g. Python Developer Intern")
        job_description = st.text_area("Job description", height=245, placeholder="Paste the complete job description here...")
        st.markdown('<div class="small-muted">Include responsibilities, required skills and preferred qualifications.</div>',unsafe_allow_html=True)
    if st.button("✨ Analyze my resume", type="primary", use_container_width=True):
        try:
            resume_text = pasted_resume.strip()
            if uploaded is not None:
                resume_text = extract_text_from_upload(uploaded)
                st.session_state.resume_name = uploaded.name
            if not resume_text:
                st.error("Please upload a resume or paste your resume text.")
            elif not job_description.strip():
                st.error("Please paste the job description.")
            else:
                with st.spinner("Reading your resume and comparing role requirements..."):
                    st.session_state.analysis = analyze_resume(resume_text, job_description, job_title or "Target role")
                st.success("Analysis completed.")
        except Exception as e:
            st.error(f"Could not analyze this file: {e}")

    result = st.session_state.analysis
    if result:
        st.markdown("---")
        st.markdown('<div class="section-title">Your analysis report</div>',unsafe_allow_html=True)
        a,b,c,d = st.columns(4)
        metrics = [
            (a, f'{result["match_score"]}%', "JOB MATCH SCORE"),
            (b, str(len(result["matched_skills"])), "MATCHED SKILLS"),
            (c, str(len(result["missing_skills"])), "SKILLS TO BUILD"),
            (d, str(result["resume_word_count"]), "RESUME WORDS"),
        ]
        for col,val,label in metrics:
            with col:
                st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{val}</div></div>',unsafe_allow_html=True)
        st.write("")
        x,y = st.columns(2)
        with x:
            st.markdown('<div class="panel"><div class="section-title">✅ Skills found in your resume</div>',unsafe_allow_html=True)
            if result["matched_skills"]:
                st.markdown("".join(f'<span class="pill good">{s}</span>' for s in result["matched_skills"]),unsafe_allow_html=True)
            else:
                st.info("No matching skills were detected. Add relevant skills only if you genuinely have them.")
            st.markdown('</div>',unsafe_allow_html=True)
        with y:
            st.markdown('<div class="panel"><div class="section-title">🎯 Skills missing from your resume</div>',unsafe_allow_html=True)
            if result["missing_skills"]:
                st.markdown("".join(f'<span class="pill missing">{s}</span>' for s in result["missing_skills"]),unsafe_allow_html=True)
            else:
                st.success("All detected job skills are present in the resume.")
            st.markdown('</div>',unsafe_allow_html=True)
        st.write("")
        st.markdown('<div class="panel"><div class="section-title">Recommended action plan</div>',unsafe_allow_html=True)
        for i, item in enumerate(result["recommendations"],1):
            st.markdown(f"**{i}. {item}**")
        st.markdown('</div>',unsafe_allow_html=True)
        st.write("")
        st.markdown('<div class="panel"><div class="section-title">Skill comparison</div>',unsafe_allow_html=True)
        chart_df = pd.DataFrame({"Status":["Matched","Missing"],"Skills":[len(result["matched_skills"]),len(result["missing_skills"])]})
        st.bar_chart(chart_df.set_index("Status"), height=180)
        st.markdown('</div>',unsafe_allow_html=True)
        report = build_report_text(result)
        st.download_button("⬇ Download analysis report (.txt)", report, file_name="PlacementPilot_Analysis_Report.txt", mime="text/plain")
        with st.expander("Show extracted resume text"):
            st.text(result["resume_text"][:12000])

elif page == "Job Tracker":
    st.markdown('<div class="hero"><h1>Job Application Tracker</h1><p>Keep your applications organized from applied to offer.</p></div>',unsafe_allow_html=True)
    tracker = load_tracker()
    with st.expander("＋ Add a job application", expanded=not bool(tracker)):
        with st.form("add_job"):
            c1,c2 = st.columns(2)
            company = c1.text_input("Company", placeholder="Company name")
            role = c2.text_input("Role", placeholder="e.g. Graduate Engineer Trainee")
            c3,c4 = st.columns(2)
            status = c3.selectbox("Status", ["Applied","Screening","Interview","Offer","Rejected"])
            applied_on = c4.date_input("Applied on", value=date.today())
            link = st.text_input("Job link (optional)")
            notes = st.text_area("Notes (optional)", height=70)
            submitted = st.form_submit_button("Save application", type="primary")
            if submitted:
                if company.strip() and role.strip():
                    tracker.append({"company":company.strip(),"role":role.strip(),"status":status,"applied_on":str(applied_on),"link":link.strip(),"notes":notes.strip()})
                    save_tracker(tracker)
                    st.success("Application saved.")
                    st.rerun()
                else:
                    st.error("Company and role are required.")
    if tracker:
        df = pd.DataFrame(tracker)
        m1,m2,m3 = st.columns(3)
        m1.metric("Total applications",len(df))
        m2.metric("Interviews",int((df["status"]=="Interview").sum()))
        m3.metric("Offers",int((df["status"]=="Offer").sum()))
        st.dataframe(df, use_container_width=True, hide_index=True)
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button("Download tracker CSV",csv,"job_tracker.csv","text/csv")
        with st.expander("Delete an application"):
            choices = [f'{i+1}. {j["company"]} — {j["role"]}' for i,j in enumerate(tracker)]
            selected = st.selectbox("Choose application",choices)
            if st.button("Delete selected application"):
                idx = choices.index(selected)
                tracker.pop(idx)
                save_tracker(tracker)
                st.rerun()
    else:
        st.info("No applications yet. Add your first job above.")

else:
    st.markdown('<div class="hero"><h1>How PlacementPilot works</h1><p>A transparent, student-friendly analysis pipeline.</p></div>',unsafe_allow_html=True)
    steps = [
        ("01 · Resume parsing","The app extracts text from PDF, DOCX or TXT files. It does not upload your file to an external service."),
        ("02 · Skill detection","A curated skill dictionary detects common programming languages, frameworks, databases, tools and workplace skills."),
        ("03 · Job comparison","Detected resume skills are compared with skills detected in the job description."),
        ("04 · Match score","The score is the percentage of detected job skills that also appear in the resume. It is a guidance metric, not an employer score."),
        ("05 · Recommendations","The app suggests which missing skills to learn and how to improve the resume honestly."),
    ]
    for title,desc in steps:
        st.markdown(f'<div class="panel" style="margin-bottom:12px"><b>{title}</b><p class="small-muted">{desc}</p></div>',unsafe_allow_html=True)
    st.warning("Important: This starter project uses transparent keyword/alias matching rather than a trained AI model. It is suitable as a working academic prototype. Do not claim that it makes hiring decisions or guarantees selection.")
