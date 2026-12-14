"""Learning plan from fixed rules, resume line rewrites from the local Ollama model."""
import re

import requests

from resume_parser import split_sections
from skills import detect_skills

URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:1.5b"

TASKS = {
    "javascript": "Build a to do list that adds, edits and deletes items.",
    "html": "Create a signup form using proper form tags and input types.",
    "css": "Make that form work well on phone and laptop screens.",
    "microservices": "Split one small app into two services that talk through REST.",
    "redis": "Cache one slow API response and set an expiry time.",
    "kafka": "Send an event from one service and read it in another.",
    "aws": "Deploy one Spring Boot app and write down every step.",
    "docker": "Write a Dockerfile and run your app in a container.",
}

# A resume point usually starts with a past tense word such as Built, Secured or Engineered.
ACTION = r"([A-Za-z]{2,}ed|built|wrote|led|made|set up)\b"

def learning_plan(missing):
    if not missing:
        return ""
    rows = [f"* **{s}**: {TASKS.get(s, 'Learn the basics and build one small example.')}" for s in missing]
    return "### Learning plan\n" + "\n".join(rows)


def pick_lines(resume_text, limit=3):
    """Return full sentences from Projects, Experience and Achievements."""
    sections = split_sections(resume_text)
    points = []
    for name in ("Projects", "Experience", "Achievements"):
        current = ""
        for raw in sections.get(name, []) + [""]:
            line = re.sub(r"^[^A-Za-z0-9]+", "", raw)
            starts_point = line != raw or re.match(ACTION, line, re.I)
            continues = current and not current.endswith(".") and not starts_point and line[:1].islower()
            if continues:
                current += " " + line
                continue
            points.append(current)
            current = line
    sentences = [p for p in points if len(p.split()) >= 6 and "|" not in p]
    # Lines that begin with an action word come first.
    sentences.sort(key=lambda p: not re.match(ACTION, p, re.I))
    return sentences[:limit]


def is_safe(new_line, originals):
    """Reject a rewrite that adds a skill or a number which is not in the resume lines."""
    source = " ".join(originals)
    new_skills = set(detect_skills(new_line)) - set(detect_skills(source))
    new_numbers = set(re.findall(r"\d+", new_line)) - set(re.findall(r"\d+", source))
    return not new_skills and not new_numbers


def clean_answer(answer, originals):
    good = []
    for line in answer.splitlines():
        line = re.sub(r"^\s*(\d+[.)]|[*•-])\s*", "", line).strip().strip('"')
        if re.match(ACTION, line, re.I) and line not in originals and is_safe(line, originals):
            good.append(line)
    return good[: len(originals)]


def ask_ai(resume_text, job_description, missing):
    plan = learning_plan(missing)
    originals = pick_lines(resume_text)
    if not originals:
        return plan or None, "No project sentences were found to improve."

    numbered = "\n".join(f"{i}. {line}" for i, line in enumerate(originals, 1))
    prompt = (
        "Rewrite each resume line in clear, strong English. Start each line with an action word "
        "such as Built or Implemented. Keep the same facts, tools and numbers. Add nothing new. "
        f"Return only the rewritten lines.\n\n{numbered}\n"
    )
    try:
        response = requests.post(
            URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_ctx": 2048, "num_predict": 250},
            },
            timeout=300,
        )
        response.raise_for_status()
        answer = response.json().get("response", "")
    except requests.ConnectionError:
        return plan or None, "Ollama is not running. Open the Ollama app and try again."
    except requests.Timeout:
        return plan or None, "The model took too long. Close other apps and try again."
    except (requests.RequestException, ValueError) as error:
        return plan or None, f"Ollama error: {error}"

    lines = clean_answer(answer, originals)
    if lines:
        rewrites = "### Suggested resume lines\n" + "\n".join(f"* {line}" for line in lines)
    else:
        rewrites = "The AI gave no safe rewrite this time. Keep your current lines."
    return (rewrites + "\n\n" + plan).strip(), None
