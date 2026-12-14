"""Job matching, evidence, role check and ATS estimate."""
import re

from resume_parser import detect_contact, split_sections
from skills import detect_skills, has_skill

PROOF_SECTIONS = ("Projects", "Experience")


def find_evidence(sections, skill):
    return [
        (section, line)
        for section, lines in sections.items()
        for line in lines
        if has_skill(line, skill)
    ]


def match_job(resume_text, job_description):
    resume = set(detect_skills(resume_text))
    job = detect_skills(job_description)
    matched = [s for s in job if s in resume]
    missing = [s for s in job if s not in resume]
    coverage = round(len(matched) / len(job) * 100) if job else None
    return {"job": job, "matched": matched, "missing": missing, "coverage": coverage}


def role_warning(resume_text, job_description):
    summary = " ".join(split_sections(resume_text).get("Summary", [])).lower()
    if not summary:
        return None
    full = r"full[\s-]?stack"
    if re.search(full, job_description, re.I) and "backend" in summary and not re.search(full, summary):
        return "Your summary says backend, but this job asks for full stack."
    if re.search(r"back[\s-]?end", job_description, re.I) and re.search(full, summary) \
            and not re.search(full, job_description, re.I):
        return "Your summary says full stack, but this job asks for backend."
    return None


def ats_score(resume_text, links, job_description=""):
    """Return (total out of 100, {category: (score, maximum)})."""
    sections = split_sections(resume_text)
    contact = detect_contact(resume_text, links)

    proof_lines = [line for name in PROOF_SECTIONS for line in sections.get(name, [])]
    proof_text = "\n".join(proof_lines)

    wanted = detect_skills(job_description) if job_description.strip() else detect_skills(resume_text)
    in_resume = [s for s in wanted if has_skill(resume_text, s)]
    proven = [s for s in wanted if has_skill(proof_text, s)]

    numbers = sum(
        1 for line in proof_lines
        if re.search(r"\d+\s*(%|\+|x\b|ms\b|users|endpoints|apis|records|tests|modules|services)", line, re.I)
    )

    keyword = round(35 * len(in_resume) / len(wanted)) if wanted else 0
    proof = round(30 * len(proven) / len(wanted)) if wanted else 0
    results = min(15, numbers * 3)
    structure = 2 * sum(1 for n in ("Summary", "Skills", "Projects", "Education") if n in sections)
    structure += 2 if ("Experience" in sections or "Achievements" in sections) else 0
    reach = sum(1 for value in contact.values() if value) * 10 // 4

    parts = {
        "Keyword match": (keyword, 35),
        "Skills shown in projects or experience": (proof, 30),
        "Measurable results": (results, 15),
        "Resume sections": (structure, 10),
        "Contact details": (reach, 10),
    }
    return sum(score for score, _ in parts.values()), parts
