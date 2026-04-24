"""Streamlit UI for Resume Analyzer & Job Matcher."""

from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path

import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from src.resume_matcher.extractor import extract_resume_profile, read_uploaded_text
from src.resume_matcher.matcher import match_resume_text_to_job_text
from src.resume_matcher.skill_bank import get_searchable_roles, resolve_role


st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")
ROLE_HISTORY_PATH = Path(".role_history.json")

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.6rem;
        padding-bottom: 2rem;
    }
    .section-gap {
        margin-top: 0.8rem;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def score_tier(score: float) -> tuple[str, str, str]:
    if score >= 80:
        return "Excellent", "#1f9d55", "Strong alignment. Focus on polishing achievements and impact metrics."
    if score >= 60:
        return "Good", "#f59f00", "Moderate fit. Add missing core skills and strengthen project relevance."
    return "Needs Improvement", "#d9480f", "Gap is high. Prioritize core role skills before applying."


def split_missing_skills(skills: set[str]) -> tuple[list[str], list[str]]:
    high_priority_markers = {
        "python",
        "sql",
        "java",
        "javascript",
        "react",
        "django",
        "flask",
        "aws",
        "azure",
        "machine learning",
        "data analysis",
    }
    high_priority = sorted([skill for skill in skills if skill in high_priority_markers])
    secondary = sorted([skill for skill in skills if skill not in high_priority_markers])
    return high_priority, secondary


def load_role_history() -> list[str]:
    if not ROLE_HISTORY_PATH.exists():
        return []
    try:
        data = json.loads(ROLE_HISTORY_PATH.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return [str(item) for item in data if str(item).strip()]
    except (json.JSONDecodeError, OSError):
        return []
    return []


def save_role_history(history: list[str]) -> None:
    try:
        ROLE_HISTORY_PATH.write_text(json.dumps(history[:25], indent=2), encoding="utf-8")
    except OSError:
        pass


def rank_role_suggestions(query: str, history: list[str], catalog: list[str]) -> list[str]:
    query_lower = query.strip().lower()
    history_index = {value.lower(): idx for idx, value in enumerate(history)}

    if query_lower:
        filtered = [value for value in catalog if query_lower in value.lower()]
    else:
        filtered = list(catalog)

    def sort_key(value: str) -> tuple[int, int, str]:
        lower_value = value.lower()
        in_history = 0 if lower_value in history_index else 1
        history_rank = history_index.get(lower_value, 9999)
        return (in_history, history_rank, lower_value)

    ordered = sorted(filtered, key=sort_key)
    return ordered[:12]


def update_history(history: list[str], role_value: str) -> list[str]:
    normalized = role_value.strip().lower()
    if not normalized:
        return history
    new_history = [item for item in history if item.lower() != normalized]
    new_history.insert(0, role_value.strip())
    return new_history[:25]


def build_pdf_report(
    role: str | None,
    score: float,
    tier: str,
    matched_skills: list[str],
    missing_skills: list[str],
    high_priority_missing: list[str],
    tips: list[str],
    profile_signals: dict[str, str],
) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50

    def draw_line(text: str, step: int = 18) -> None:
        nonlocal y
        if y < 70:
            pdf.showPage()
            y = height - 50
        pdf.drawString(40, y, text)
        y -= step

    pdf.setTitle("Resume Analysis Report")
    pdf.setFont("Helvetica-Bold", 14)
    draw_line("Resume Analyzer & Job Matcher Report", step=24)
    pdf.setFont("Helvetica", 11)
    draw_line(f"Role Input: {role or 'auto'}")
    draw_line(f"Match Score: {score}%")
    draw_line(f"Tier: {tier}")
    draw_line("")

    pdf.setFont("Helvetica-Bold", 12)
    draw_line("Resume Signals (Privacy-friendly)", step=20)
    pdf.setFont("Helvetica", 11)
    for key, value in profile_signals.items():
        draw_line(f"- {key}: {value}")
    draw_line("")

    pdf.setFont("Helvetica-Bold", 12)
    draw_line("Matched Skills", step=20)
    pdf.setFont("Helvetica", 11)
    if matched_skills:
        for skill in matched_skills:
            draw_line(f"- {skill}")
    else:
        draw_line("- None")
    draw_line("")

    pdf.setFont("Helvetica-Bold", 12)
    draw_line("Missing Skills", step=20)
    pdf.setFont("Helvetica", 11)
    if missing_skills:
        for skill in missing_skills:
            draw_line(f"- {skill}")
    else:
        draw_line("- None")
    draw_line("")

    if high_priority_missing:
        pdf.setFont("Helvetica-Bold", 12)
        draw_line("High Priority Missing", step=20)
        pdf.setFont("Helvetica", 11)
        for skill in high_priority_missing:
            draw_line(f"- {skill}")
        draw_line("")

    pdf.setFont("Helvetica-Bold", 12)
    draw_line("Improvement Tips", step=20)
    pdf.setFont("Helvetica", 11)
    for tip in tips:
        draw_line(f"- {tip}")

    pdf.save()
    return buffer.getvalue()


st.title("Resume Analyzer & Job Matcher")
st.caption("Simple workflow: choose role, upload files, click analyze.")

if "role_history" not in st.session_state:
    st.session_state.role_history = load_role_history()

if "role_input" not in st.session_state:
    st.session_state.role_input = ""

catalog_roles = get_searchable_roles()

with st.container(border=True):
    st.markdown("### Role")
    role_col1, role_col2 = st.columns([2, 1])
    with role_col1:
        search_query = st.text_input(
            "Type role (optional)",
            key="role_input",
            placeholder="e.g., frontend developer, full stack, data analyst",
        )

    suggested_roles = rank_role_suggestions(search_query, st.session_state.role_history, catalog_roles)
    dropdown_options = ["None"] + suggested_roles
    with role_col2:
        selected_role = st.selectbox("Select suggestion", options=dropdown_options, index=0)

    st.caption("You can type a role or choose from suggestions. Recent roles appear first.")

typed_role = st.session_state.role_input.strip()
role: str | None
if typed_role:
    role = typed_role
elif selected_role != "None":
    role = selected_role
else:
    role = None

if role:
    canonical_role = resolve_role(role)
    if canonical_role:
        st.success(f"Role pack applied: {canonical_role}")
    else:
        st.info("No exact role pack found for this role text. Using base skill matching.")

with st.container(border=True):
    st.markdown("### Upload Files")
    col_left, col_right = st.columns(2)
    with col_left:
        resume_file = st.file_uploader("Upload Resume (.txt or .pdf)", type=["txt", "pdf"], key="resume")
    with col_right:
        job_file = st.file_uploader("Upload Job Description (.txt or .pdf)", type=["txt", "pdf"], key="job")

analyze_clicked = st.button(
    "Analyze Match",
    type="primary",
    disabled=not (resume_file and job_file),
)

if not (resume_file and job_file):
    st.info("Upload both files to enable analysis.")

if analyze_clicked:
    try:
        if role:
            st.session_state.role_history = update_history(st.session_state.role_history, role)
            save_role_history(st.session_state.role_history)

        resume_text = read_uploaded_text(resume_file.name, resume_file.getvalue())
        job_text = read_uploaded_text(job_file.name, job_file.getvalue())
        profile = extract_resume_profile(resume_text)
        result = match_resume_text_to_job_text(resume_text, job_text, role=role)
        tier, tier_color, tier_tip = score_tier(result.score)
        high_priority_missing, secondary_missing = split_missing_skills(result.missing_skills)

        with st.container(border=True):
            st.subheader("Analysis Summary")
            score_col, tier_col = st.columns([2, 1])
            with score_col:
                st.metric("Match Score", f"{result.score}%")
                st.progress(min(max(result.score / 100, 0.0), 1.0))
            with tier_col:
                st.markdown(
                    f"""
                    <div style="border-radius:10px;padding:10px;background:{tier_color};color:white;text-align:center;font-weight:700;">
                        {tier}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.caption(tier_tip)

        with st.container(border=True):
            st.subheader("Resume Readiness Snapshot")
            st.caption("Personal details are intentionally hidden in this UI.")
            profile_signals = {
                "Contact details detected": "Yes" if (profile.email or profile.phone) else "No",
                "Experience mentioned": "Yes" if profile.experience_years is not None else "No",
                "Education mentioned": "Yes" if bool(profile.education) else "No",
                "Resume skills detected": str(len(result.resume_skills)),
            }
            signal_col1, signal_col2, signal_col3, signal_col4 = st.columns(4)
            signal_col1.metric("Contact", profile_signals["Contact details detected"])
            signal_col2.metric("Experience", profile_signals["Experience mentioned"])
            signal_col3.metric("Education", profile_signals["Education mentioned"])
            signal_col4.metric("Resume Skills", profile_signals["Resume skills detected"])

        with st.container(border=True):
            stat_col1, stat_col2, stat_col3 = st.columns(3)
            stat_col1.metric("Job Skills", len(result.job_skills))
            stat_col2.metric("Matched", len(result.matched_skills))
            stat_col3.metric("Missing", len(result.missing_skills))

        with st.container(border=True):
            list_col1, list_col2 = st.columns(2)
            with list_col1:
                st.markdown("### Matched Skills")
                if result.matched_skills:
                    for skill in sorted(result.matched_skills):
                        st.write(f"- {skill}")
                else:
                    st.write("No matched skills found.")

            with list_col2:
                st.markdown("### Missing Skills")
                if high_priority_missing:
                    st.markdown("High Priority")
                    for skill in high_priority_missing:
                        st.write(f"- {skill}")
                if secondary_missing:
                    st.markdown("Secondary")
                    for skill in secondary_missing:
                        st.write(f"- {skill}")
                if not result.missing_skills:
                    st.success("No missing skills. Great fit for this role.")

        tips: list[str] = []
        if high_priority_missing:
            tips.append("Add at least one project or internship bullet covering each high-priority missing skill.")
        if secondary_missing:
            tips.append("Strengthen secondary skills using certifications, workshops, or practical mini-projects.")
        tips.append("Use measurable impact bullets such as improved accuracy by 15% or reduced processing time by 20%.")

        with st.container(border=True):
            st.markdown("### Resume Improvement Tips")
            for tip in tips:
                st.write(f"- {tip}")

        report_pdf = build_pdf_report(
            role=role,
            score=result.score,
            tier=tier,
            matched_skills=sorted(result.matched_skills),
            missing_skills=sorted(result.missing_skills),
            high_priority_missing=high_priority_missing,
            tips=tips,
            profile_signals=profile_signals,
        )

        with st.container(border=True):
            st.download_button(
                "Download Analysis Report (PDF)",
                data=report_pdf,
                file_name="resume_analysis_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

    except Exception as exc:
        st.error(f"Could not analyze files: {exc}")
