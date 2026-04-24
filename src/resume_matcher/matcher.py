"""Resume-to-job matching logic."""

from __future__ import annotations

from dataclasses import dataclass

from .extractor import extract_skills, read_text


@dataclass(frozen=True)
class MatchResult:
    resume_skills: set[str]
    job_skills: set[str]
    matched_skills: set[str]
    missing_skills: set[str]
    score: float


def match_resume_text_to_job_text(
    resume_text: str,
    job_text: str,
    role: str | None = None,
) -> MatchResult:
    resume_skills = extract_skills(resume_text, role=role)
    job_skills = extract_skills(job_text, role=role)

    if not job_skills:
        return MatchResult(
            resume_skills=resume_skills,
            job_skills=job_skills,
            matched_skills=set(),
            missing_skills=set(),
            score=0.0,
        )

    matched_skills = resume_skills & job_skills
    missing_skills = job_skills - resume_skills
    score = round((len(matched_skills) / len(job_skills)) * 100, 2)

    return MatchResult(
        resume_skills=resume_skills,
        job_skills=job_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        score=score,
    )


def match_resume_to_job(
    resume_path: str,
    job_description_path: str,
    role: str | None = None,
) -> MatchResult:
    resume_text = read_text(resume_path)
    job_text = read_text(job_description_path)
    return match_resume_text_to_job_text(resume_text, job_text, role=role)
