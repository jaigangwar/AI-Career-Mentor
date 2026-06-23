import streamlit as st
import json
import PyPDF2
from ui_components import (
    load_custom_css, inject_interactive_bg, render_nav_header, render_page_header,
    render_metric_row, render_section_label, render_list_card, render_tag_group,
    render_timeline_step, render_gauge_chart, render_radar_chart
)
from graph import build_graph

st.set_page_config(page_title="Career Mentor Pro", page_icon="🔷", layout="wide", initial_sidebar_state="collapsed")
load_custom_css()
inject_interactive_bg()


def extract_text_from_pdf(uploaded_file):
    reader = PyPDF2.PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text


def safe_get(data, key, default=None):
    return data.get(key, default) if isinstance(data, dict) else default


def to_list(val):
    if isinstance(val, list):
        return val
    if isinstance(val, str):
        return [v.strip() for v in val.split(',') if v.strip()] if ',' in val else [val]
    if isinstance(val, dict):
        return [f"{k}: {v}" for k, v in val.items() if not isinstance(v, (dict, list))]
    return []


def extract_score(data, key, fallback=50):
    val = safe_get(data, key, fallback)
    if isinstance(val, str):
        digits = ''.join(c for c in val if c.isdigit() or c == '.')
        try:
            return min(100, max(0, float(digits)))
        except:
            return fallback
    try:
        return min(100, max(0, float(val)))
    except:
        return fallback


def main():
    render_nav_header()

    if 'final_state' not in st.session_state:
        st.session_state.final_state = None

    if st.session_state.final_state is None:
        render_input_view()
    else:
        render_results_view(st.session_state.final_state)


def render_input_view():
    render_page_header(
        "New Career Assessment",
        "Upload your resume and define a target role. Our 11 AI agents will analyze everything."
    )

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        render_section_label("Step 1 — Upload Resume")
        uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
        if uploaded_file:
            st.markdown(f'<div style="display:flex;align-items:center;gap:8px;margin-top:8px;padding:10px 14px;background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.2);border-radius:10px;"><span style="color:#4ade80;font-size:0.85rem;font-weight:500;">✓ {uploaded_file.name} ready</span></div>', unsafe_allow_html=True)

    with col_right:
        render_section_label("Step 2 — Define Target")
        target_option = st.radio("Type", ["Match against a specific Job Description", "General career path guidance"], label_visibility="collapsed")
        target_type = "JD" if "Job Description" in target_option else "Career Goal"
        job_description = ""
        career_goal = ""
        if target_type == "JD":
            job_description = st.text_area("Job Description", height=140, placeholder="Paste the full job description here...")
        else:
            career_goal = st.text_input("Target Role", placeholder="e.g., Data Scientist, AI Engineer")

    st.markdown('<div style="height:20px;"></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([2, 1, 2])
    with c2:
        analyze_btn = st.button("Run Assessment →")

    if analyze_btn:
        if not uploaded_file:
            st.error("Upload a resume to continue.")
            return
        if target_type == "JD" and not job_description:
            st.error("Paste a job description to continue.")
            return
        if target_type == "Career Goal" and not career_goal:
            st.error("Enter a target role to continue.")
            return

        with st.status("Running assessment...", expanded=True) as status:
            st.write("Parsing resume...")
            resume_text = extract_text_from_pdf(uploaded_file)
            initial_state = {
                "resume_text": resume_text, "target_type": target_type,
                "job_description": job_description if target_type == "JD" else None,
                "career_goal": career_goal if target_type == "Career Goal" else None,
                "parsed_profile": {}, "jd_analysis": None, "career_intelligence": None,
                "gap_analysis": {}, "ats_score": {}, "recommendations": {},
                "learning_roadmap": {}, "project_recommendations": {},
                "interview_prep": {}, "career_coach_plan": {}, "final_report": ""
            }
            steps = ["Analyzing resume...", "Evaluating target...", "Gap analysis...",
                     "ATS optimization...", "Building recommendations...", "Creating roadmap...",
                     "Generating projects...", "Interview prep...", "Career coaching...", "Compiling report..."]
            for s in steps:
                st.write(s)
            try:
                workflow = build_graph()
                final_state = workflow.invoke(initial_state)
                status.update(label="Complete", state="complete", expanded=False)
                st.session_state.final_state = final_state
                st.rerun()
            except Exception as e:
                status.update(label="Failed", state="error")
                st.error(f"Error: {str(e)}")


def render_results_view(fs):
    render_page_header("Career Assessment Results", "Your personalized career analysis is ready.")

    c1, c2 = st.columns([6, 1])
    with c2:
        if st.button("New Analysis"):
            st.session_state.final_state = None
            st.rerun()

    profile = safe_get(fs, 'parsed_profile', {})
    gap = safe_get(fs, 'gap_analysis', {})
    ats = safe_get(fs, 'ats_score', {})
    recs = safe_get(fs, 'recommendations', {})
    roadmap = safe_get(fs, 'learning_roadmap', {})
    projects = safe_get(fs, 'project_recommendations', {})
    interview = safe_get(fs, 'interview_prep', {})
    coach = safe_get(fs, 'career_coach_plan', {})

    ats_val = int(extract_score(ats, 'ATS Score', 55))
    try:
        match_val = int(float(''.join(c for c in str(safe_get(gap, 'Match Percentage', '60')) if c.isdigit() or c == '.')))
    except:
        match_val = 60
    career_val = int((ats_val + match_val) / 2)

    render_metric_row([
        ("ATS Score", f"{ats_val}%", "Optimizable", "up" if ats_val > 60 else "down"),
        ("Skill Match", f"{match_val}%", "Based on profile", "up" if match_val > 50 else "down"),
        ("Career Readiness", f"{career_val}%", "Overall score", "up" if career_val > 55 else "down"),
    ])

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Gap Analysis", "Recommendations", "Roadmap", "Interview Prep"])

    with tab1:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            render_gauge_chart(ats_val, "ATS Score")
        with col_g2:
            cats = ['Technical', 'Domain', 'Communication', 'Experience', 'Projects', 'Portfolio']
            base = match_val / 12
            vals = [min(10, base + 2), min(10, base + 1), min(10, base + 3), min(10, base), min(10, base + 1.5), max(1, base - 1)]
            render_radar_chart(cats, vals, "Profile Strength")

        render_section_label("Candidate Summary")
        summary = safe_get(profile, 'Candidate Summary', '')
        if summary:
            st.markdown(f'<p style="font-size:0.92rem;color:#d4d4d8;line-height:1.8;margin:0 0 16px;">{summary}</p>', unsafe_allow_html=True)
        tech = safe_get(profile, 'Technical Skills', [])
        if tech:
            render_tag_group("Skills", to_list(tech), "#6366f1")
        render_section_label("ATS Optimization")
        missing_kw = safe_get(ats, 'Missing Keywords', [])
        if missing_kw:
            render_tag_group("Missing Keywords", to_list(missing_kw), "#ef4444")
        opt_tips = safe_get(ats, 'Resume Optimization Suggestions', [])
        if opt_tips:
            render_list_card("Optimization Tips", to_list(opt_tips))

    with tab2:
        render_section_label("Strengths")
        render_tag_group("", to_list(safe_get(gap, 'Strength Areas', [])), "#22c55e")
        render_section_label("Weaknesses")
        render_tag_group("", to_list(safe_get(gap, 'Weak Areas', [])), "#ef4444")
        render_section_label("Missing Skills")
        render_tag_group("", to_list(safe_get(gap, 'Missing Skills', [])), "#a855f7")
        render_section_label("Learning Priorities")
        render_list_card("Priority Actions", to_list(safe_get(gap, 'Learning Priorities', [])), "#f59e0b")
        readiness = safe_get(gap, 'Readiness Assessment', '')
        if readiness:
            render_section_label("Readiness Assessment")
            st.markdown(f'<div style="background:rgba(24,24,27,0.7);border:1px solid #27272a;border-radius:14px;padding:20px;backdrop-filter:blur(8px);"><p style="font-size:0.9rem;color:#d4d4d8;line-height:1.8;margin:0;">{readiness}</p></div>', unsafe_allow_html=True)

    with tab3:
        for key, accent in [("Resume Improvement Suggestions", "#6366f1"), ("Technical Improvement Areas", "#8b5cf6"),
                            ("Soft Skill Recommendations", "#22c55e"), ("Portfolio Suggestions", "#f59e0b"), ("GitHub Improvement Suggestions", "#71717a")]:
            data = safe_get(recs, key, [])
            if data:
                render_list_card(key, to_list(data), accent)
        if coach:
            render_section_label("Career Coach")
            for k, v in coach.items():
                render_list_card(k, to_list(v) if isinstance(v, (list, dict)) else [str(v)])

    with tab4:
        render_section_label("Learning Roadmap")
        for key, label, num in [("30-Day Roadmap", "Foundation", "01"), ("60-Day Roadmap", "Intermediate", "02"), ("90-Day Roadmap", "Advanced", "03")]:
            data = safe_get(roadmap, key, None)
            if data:
                render_timeline_step(num, f"Phase {num} — {label}", data)
        render_section_label("Portfolio Projects")
        for key in ["Beginner Projects", "Intermediate Projects", "Advanced Portfolio Projects"]:
            data = safe_get(projects, key, [])
            if data:
                render_list_card(key, to_list(data), "#6366f1")

    with tab5:
        for key, accent in [("Resume-Based Questions", "#6366f1"), ("Technical Questions", "#8b5cf6"),
                            ("Behavioral Questions", "#22c55e"), ("HR Questions", "#f59e0b"), ("Scenario-Based Questions", "#ef4444")]:
            data = safe_get(interview, key, [])
            if data:
                render_list_card(key, to_list(data), accent)

    st.markdown('<div style="height:24px;"></div>', unsafe_allow_html=True)
    render_section_label("Full Report")
    report = safe_get(fs, 'final_report', '')
    if report:
        with st.expander("View complete career report", expanded=False):
            st.markdown(report)


if __name__ == "__main__":
    main()
