# AI Resume Analyzer

A web app that compares a resume with a job description and shows what to improve.

![App screenshot](screenshots/home.png)
![Score breakdown](screenshots/score.png)

## Features

* Reads text and links from a PDF resume
* Matches resume skills with the job description
* Shows where each skill appears in the resume
* Gives a rule based ATS estimate with a score breakdown
* Rewrites project lines using a local AI model
* Suggests a practice task for each missing skill

## Tech stack

Python, Streamlit, PyPDF, Ollama (qwen2.5:1.5b)

## How to run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5:1.5b
streamlit run app\main.py
```

## Tests

```
python tests\test_app.py
```

## Design decision

Scores come from fixed rules, so the same input gives the same result.
The AI only rewrites resume lines, and the app rejects rewrites that add
a new listed skill or number.

## Limitations

* Only skills listed in `app/skills.py` are detected
* Scanned image resumes are not supported
* The ATS estimate is not a real employer score

**Live app:** https://ai-resume-analyzer-zyphymitqyle98wxzodquw.streamlit.app/

AI line rewriting works only when the app runs locally with Ollama.