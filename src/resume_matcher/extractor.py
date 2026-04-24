"""Text and keyword extraction utilities."""

from __future__ import annotations

import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PyPDF2 import PdfReader
from nltk.stem import PorterStemmer
from spacy.matcher import PhraseMatcher
import spacy

from .skill_bank import get_skill_keywords


stemmer = PorterStemmer()
_NLP = spacy.blank("en")


EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_PATTERN = re.compile(r"(?:\+\d{1,3}[\s-]?)?(?:\(?\d{3}\)?[\s-]?)?\d{3}[\s-]?\d{4}")
EXPERIENCE_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience",
    re.IGNORECASE,
)
EDUCATION_KEYWORDS = (
    "b.tech",
    "b.e",
    "bachelor",
    "m.tech",
    "m.e",
    "master",
    "phd",
    "doctorate",
    "bsc",
    "msc",
    "bca",
    "mca",
)


@dataclass(frozen=True)
class ResumeProfile:
    name: str | None
    email: str | None
    phone: str | None
    education: list[str]
    experience_years: float | None


def read_text(path: str) -> str:
    """Read plain text or PDF files and return extracted text."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        return _read_pdf(file_path)

    raise ValueError("Unsupported file type. Use .txt or .pdf")


def _read_pdf(file_path: Path) -> str:
    reader = PdfReader(str(file_path))
    chunks: list[str] = []
    for page in reader.pages:
        chunks.append(page.extract_text() or "")
    return "\n".join(chunks)


def read_uploaded_text(file_name: str, file_bytes: bytes) -> str:
    """Read uploaded .txt or .pdf content and return text."""
    suffix = Path(file_name).suffix.lower()
    if suffix == ".txt":
        return file_bytes.decode("utf-8", errors="ignore")
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(file_bytes))
        chunks: list[str] = []
        for page in reader.pages:
            chunks.append(page.extract_text() or "")
        return "\n".join(chunks)

    raise ValueError("Unsupported file type. Use .txt or .pdf")


def extract_resume_profile(text: str) -> ResumeProfile:
    """Extract basic profile fields from resume text using regex heuristics."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lower_text = text.lower()

    name = _extract_name(lines)
    email_match = EMAIL_PATTERN.search(text)
    phone_match = PHONE_PATTERN.search(text)

    education = sorted({keyword for keyword in EDUCATION_KEYWORDS if keyword in lower_text})

    experience_years: float | None = None
    exp_matches = [float(value) for value in EXPERIENCE_PATTERN.findall(text)]
    if exp_matches:
        experience_years = max(exp_matches)

    return ResumeProfile(
        name=name,
        email=email_match.group(0) if email_match else None,
        phone=phone_match.group(0) if phone_match else None,
        education=education,
        experience_years=experience_years,
    )


def _extract_name(lines: list[str]) -> str | None:
    for line in lines[:8]:
        if any(char.isdigit() for char in line):
            continue
        if "@" in line or ":" in line:
            continue

        words = line.split()
        if 2 <= len(words) <= 5 and all(word.replace(".", "").isalpha() for word in words):
            return line

    return None


def _normalize_tokens(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9+#.]+", text.lower())


def _build_ngrams(tokens: list[str], n: int) -> set[str]:
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def _extract_with_spacy(text: str, skills: set[str]) -> set[str]:
    canonical = {skill.lower(): skill for skill in skills}
    matcher = PhraseMatcher(_NLP.vocab, attr="LOWER")
    patterns = [_NLP.make_doc(skill) for skill in canonical]
    matcher.add("SKILLS", patterns)

    doc = _NLP(text)
    found_lower = {doc[start:end].text.lower() for _, start, end in matcher(doc)}
    return {canonical[skill] for skill in found_lower if skill in canonical}


def extract_skills(text: str, role: str | None = None) -> set[str]:
    """Extract known skills with spaCy phrase matching and stem-aware fallback."""
    skills = get_skill_keywords(role)
    tokens = _normalize_tokens(text)
    unigrams = set(tokens)
    bigrams = _build_ngrams(tokens, 2)
    trigrams = _build_ngrams(tokens, 3)
    token_space = unigrams | bigrams | trigrams

    stemmed_tokens = {stemmer.stem(token) for token in unigrams}

    found: set[str] = _extract_with_spacy(text.lower(), skills)
    for skill in skills:
        skill_lower = skill.lower()
        if skill_lower in token_space:
            found.add(skill)
            continue

        skill_parts = _normalize_tokens(skill_lower)
        if not skill_parts:
            continue

        skill_stems = {stemmer.stem(part) for part in skill_parts}
        if skill_stems.issubset(stemmed_tokens):
            found.add(skill)

    return found
