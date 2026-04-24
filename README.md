# Resume Analyzer & Job Matcher

A Python tool that analyzes resumes and matches them against job descriptions.

## Features

- Read resume/job files in `.txt` and `.pdf`
- NLP-based keyword extraction with spaCy phrase matching + NLTK stemming fallback
- Extract key resume fields (name, email, phone, education keywords, experience years)
- Match resume skills with job requirements
- Compute match score (example: `75.0%`)
- Suggest missing skills to improve resume quality
- Role-aware matching with typed role input + suggestion selection
- Role alias support (example: `full stack`, `frontend developer`, `data analyst`)
- Role-specific skill packs:
  - `data_analyst`
  - `backend_developer`
  - `ml_engineer`
  - `full_stack_developer`
  - `frontend_developer`
- Privacy-friendly resume readiness snapshot in UI
- Download analysis report as PDF

## Project Structure

```text
Resume-Analyzer-and-Job-Matcher/
  app.py
  src/
    resume_matcher/
      __init__.py
      cli.py
      extractor.py
      matcher.py
      skill_bank.py
  requirements.txt
  README.md
```

## Setup

```bash
pip install -r requirements.txt
```

## Run (CLI)

```bash
python -m src.resume_matcher.cli --resume path/to/resume.txt --job path/to/job_description.txt
```

Role-aware run:

```bash
python -m src.resume_matcher.cli --resume path/to/resume.pdf --job path/to/job_description.txt --role data_analyst
```

List available roles:

```bash
python -m src.resume_matcher.cli --list-roles
```

## Streamlit Web App

Run the web UI:

```bash
python -m streamlit run app.py
```

What you get:

- Upload resume and job description (`.txt` or `.pdf`)
- Role section with both:
  - typed role input
  - suggestion dropdown
- Match score with progress bar
- Matched skills and missing skills suggestions
- Privacy-friendly resume readiness snapshot (without displaying personal details)
- Download analysis report as PDF
- Resume improvement tips based on missing skills

## Example Output

```text
=== Resume Analyzer & Job Matcher ===
Match Score: 85.71%

Matched Skills:
- git
- pandas
- power bi
- python
- sql
- teamwork

Missing Skills (Suggestions):
- communication
```
