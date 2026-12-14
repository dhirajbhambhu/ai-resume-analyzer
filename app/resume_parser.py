"""PDF reading, contact details and section detection."""
import re

from pypdf import PdfReader

HEADINGS = {
    "Summary": r"(professional |career )?(summary|objective)|profile|about me",
    "Skills": r"(technical |key )?skills( (and|&) (tools|technologies))?",
    "Projects": r"((academic|personal|key) )?projects?|project experience",
    "Education": r"education|academic (details|qualifications?)",
    "Experience": r"((work|professional) )?experience|internships?",
    "Achievements": r"achievements?( (and|&) activities)?|certifications?( (and|&) achievements)?",
}


def read_pdf(file):
    pdf = PdfReader(file)
    text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    links = []
    for page in pdf.pages:
        for annotation in page.get("/Annots") or []:
            try:
                action = annotation.get_object().get("/A")
                uri = action.get_object().get("/URI") if action else None
            except Exception:
                continue
            if uri and str(uri) not in links:
                links.append(str(uri))
    return text, links


def heading_of(line):
    """Return (section, rest of line) if the line is a heading, else (None, line)."""
    head, _, rest = line.partition(":")
    head = head.strip()
    for section, pattern in HEADINGS.items():
        if re.fullmatch(pattern, head, re.I):
            return section, rest.strip()
    return None, line


def split_sections(text):
    sections = {}
    current = "Other"
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip(" •\t-")
        if not line:
            continue
        found, line = heading_of(line)
        if found:
            current = found
            sections.setdefault(current, [])
        if line:
            sections.setdefault(current, []).append(line)
    return sections


def detect_contact(text, links):
    combined = text + "\n" + "\n".join(links)
    email = re.search(r"[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}", combined)
    phone = re.search(r"(?<!\d)(\+?91[-\s]?)?[6789]\d{4}[-\s]?\d{5}(?!\d)", text)
    return {
        "Email": email.group(0) if email else None,
        "Phone": phone.group(0) if phone else None,
        "LinkedIn": "Found" if "linkedin.com" in combined.lower() else None,
        "GitHub": "Found" if "github.com" in combined.lower() else None,
    }
