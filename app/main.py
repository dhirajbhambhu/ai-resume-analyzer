import hashlib
import html

import streamlit as st

from ai import ask_ai
from resume_parser import detect_contact, read_pdf, split_sections
from scoring import ats_score, find_evidence, match_job, role_warning
from skills import detect_skills

st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")

st.markdown(
    """
<style>
.block-container {max-width: 1100px; padding-top: 3.5rem;}
.hero {background: linear-gradient(135deg, #4F46E5, #7C3AED); color: white;
       padding: 28px 32px; border-radius: 18px; margin-bottom: 22px;}
.hero h1 {color: white; margin: 0; padding: 0; font-size: 2rem;}
.hero p {margin: 8px 0 0; opacity: .92;}
.card {border: 1px solid #374151; border-radius: 16px; padding: 18px 20px;
       background: #1F2937; height: 100%; margin-bottom: 10px;}
.card .label {color: #9CA3AF; font-size: .9rem;}
.card .value {font-size: 2rem; font-weight: 700; line-height: 1.3;}
.card .note {color: #9CA3AF; font-size: .85rem;}
.chip {display: inline-block; padding: 6px 14px; margin: 0 8px 8px 0;
       border-radius: 999px; font-size: .9rem; font-weight: 500;}
.good {background: #14532D; color: #BBF7D0;}
.bad {background: #78350F; color: #FDE68A;}
.plain {background: #312E81; color: #C7D2FE;}
</style>
""",
    unsafe_allow_html=True,
)


def card(column, label, value, note, color="#F9FAFB"):
    column.markdown(
        f'<div class="card"><div class="label">{label}</div>'
        f'<div class="value" style="color:{color}">{value}</div>'
        f'<div class="note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def chips(items, style):
    if not items:
        st.caption("None")
        return
    st.markdown(
        "".join(f'<span class="chip {style}">{html.escape(i)}</span>' for i in items),
        unsafe_allow_html=True,
    )


def colour_for(value):
    if value >= 75:
        return "#4ADE80"
    return "#FBBF24" if value >= 50 else "#F87171"


st.markdown(
    '<div class="hero"><h1>📄 AI Resume Analyzer</h1>'
    "<p>See how well your resume fits a job and what to improve next.</p></div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Your details")
    uploaded = st.file_uploader("1. Upload resume (PDF)", type=["pdf"])
    job_description = st.text_area(
        "2. Paste job description", height=280, placeholder="Paste the full job post here"
    )
    st.button("Analyze", type="primary", width="stretch")
    st.caption(
        "The app does not save your resume. For AI help, project lines are sent "
        "to an AI service. Google may use free tier data to improve its products."
    )

if not uploaded:
    steps = st.columns(3)
    card(steps[0], "Step 1", "Upload", "Add your resume as a PDF in the left panel.")
    card(steps[1], "Step 2", "Paste", "Add the job description you want to apply for.")
    card(steps[2], "Step 3", "Improve", "Check your score, skill gaps and suggestions.")
    st.stop()

try:
    text, links = read_pdf(uploaded)
except Exception as error:
    st.error(f"Could not read this PDF. Try saving it again. Details: {error}")
    st.stop()

if not text.strip():
    st.error("No readable text found. A scanned image PDF will not work.")
    st.stop()

# Clear old AI output when the resume or job description changes.
current = hashlib.sha256((text + job_description).encode("utf8", "ignore")).hexdigest()
if st.session_state.get("input_id") != current:
    st.session_state.input_id = current
    st.session_state.advice = None
    st.session_state.problem = None

sections = split_sections(text)
contact = detect_contact(text, links)
skills = detect_skills(text)
match = match_job(text, job_description)
total, parts = ats_score(text, links, job_description)

columns = st.columns(4)
card(columns[0], "ATS estimate", f"{total}/100", "This app's own estimate", colour_for(total))
if match["coverage"] is None:
    card(columns[1], "Job match", "Not set", "Add a job description")
    card(columns[3], "Missing skills", "Not set", "Add a job description")
else:
    card(columns[1], "Job match", f"{match['coverage']}%",
         f"{len(match['matched'])} of {len(match['job'])} skills", colour_for(match["coverage"]))
    card(columns[3], "Missing skills", len(match["missing"]), "Asked by the job")
card(columns[2], "Skills found", len(skills), "In your resume")

if job_description.strip() and not match["job"]:
    st.warning("No known skill was found in this job description. Paste the full job post.")

next_tab, skill_tab, score_tab, ai_tab, detail_tab = st.tabs(
    ["✅ What to fix", "🎯 Skills", "📊 Score", "✨ AI help", "📄 Resume details"]
)

with next_tab:
    fixes = []
    warning = role_warning(text, job_description)
    if warning:
        fixes.append(("Update your summary", warning))
    if match["missing"]:
        fixes.append(("Close skill gaps", "Not found in your resume: " + ", ".join(match["missing"])
                      + ". Add a skill only if you really have it."))
    score, maximum = parts["Skills shown in projects or experience"]
    if score < maximum * 0.7:
        fixes.append(("Show skills in your projects", "Mention the tools you used inside each project point."))
    score, maximum = parts["Measurable results"]
    if score < maximum:
        fixes.append(("Add real numbers", "Mention true counts such as APIs, tests or users."))
    missing_contact = [name for name, value in contact.items() if not value]
    if missing_contact:
        fixes.append(("Complete contact details", "Add: " + ", ".join(missing_contact)))

    if not fixes:
        st.success("No major problem found. Read your resume once more before applying.")
    for number, (title, detail) in enumerate(fixes, 1):
        with st.container(border=True):
            st.markdown(f"**{number}. {title}**")
            st.write(detail)

with skill_tab:
    if match["job"]:
        st.subheader("Matched")
        chips(match["matched"], "good")
        st.subheader("Missing")
        chips(match["missing"], "bad")
        if match["matched"]:
            st.subheader("Where a skill appears")
            chosen = st.selectbox("Choose a skill", match["matched"])
            for section, line in find_evidence(sections, chosen):
                with st.container(border=True):
                    st.caption(section)
                    st.text(line)
    else:
        st.subheader("Skills in your resume")
        chips(skills, "plain")

with score_tab:
    for name, (score, maximum) in parts.items():
        st.progress(score / maximum, text=f"**{name}**: {score} of {maximum}")
    st.caption("A fixed formula from this app. Real employer systems work differently.")

with ai_tab:
    st.write("Get clearer resume lines from AI and a plan for missing skills.")
    if st.button("Get suggestions", type="primary"):
        with st.spinner("Writing suggestions. This can take a few minutes."):
            answer, problem = ask_ai(text, job_description, match["missing"])
        st.session_state.advice = answer
        st.session_state.problem = problem
    if st.session_state.problem:
        st.error(st.session_state.problem)
    if st.session_state.advice:
        with st.container(border=True):
            st.markdown(st.session_state.advice)
        st.download_button("Download suggestions", st.session_state.advice, "suggestions.txt")
        st.caption("Use a line only if it is completely true.")

with detail_tab:
    left, right = st.columns(2)
    with left:
        st.subheader("Contact")
        for label, value in contact.items():
            st.text(f"{'✅' if value else '❌'} {label}: {value or 'Not found'}")
    with right:
        st.subheader("Sections")
        chips([name for name in sections if name != "Other"], "plain")
    with st.expander("Text read from your PDF"):
        st.text(text)
    with st.expander("Links in your PDF"):
        st.text("\n".join(links) or "No clickable links found.")