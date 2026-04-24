"""Centralized skill keywords used for matching."""

import re

BASE_SKILL_KEYWORDS = {
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "html",
    "css",
    "javascript",
    "typescript",
    "react",
    "angular",
    "node",
    "nodejs",
    "django",
    "flask",
    "fastapi",
    "spring",
    "spring boot",
    "git",
    "github",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "rest",
    "api",
    "machine learning",
    "deep learning",
    "nlp",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "data analysis",
    "data structures",
    "algorithms",
    "problem solving",
    "communication",
    "teamwork",
    "leadership",
    "power bi",
    "tableau",
}

ROLE_SKILL_PACKS = {
    "data_analyst": {
        "excel",
        "statistics",
        "data visualization",
        "etl",
        "reporting",
        "dashboards",
    },
    "backend_developer": {
        "microservices",
        "redis",
        "oop",
        "unit testing",
        "system design",
        "ci/cd",
    },
    "ml_engineer": {
        "feature engineering",
        "model deployment",
        "mlops",
        "xgboost",
        "computer vision",
        "prompt engineering",
    },
    "full_stack_developer": {
        "html",
        "css",
        "javascript",
        "typescript",
        "react",
        "node",
        "nodejs",
        "express",
        "mongodb",
        "sql",
        "rest",
        "api",
        "docker",
    },
    "frontend_developer": {
        "html",
        "css",
        "javascript",
        "typescript",
        "react",
        "angular",
        "redux",
        "nextjs",
        "tailwind",
        "responsive design",
        "ui/ux",
    },
}

ROLE_ALIASES = {
    "data analyst": "data_analyst",
    "analyst": "data_analyst",
    "backend": "backend_developer",
    "backend developer": "backend_developer",
    "machine learning": "ml_engineer",
    "ml": "ml_engineer",
    "ml engineer": "ml_engineer",
    "full stack": "full_stack_developer",
    "full-stack": "full_stack_developer",
    "fullstack": "full_stack_developer",
    "full stack developer": "full_stack_developer",
    "frontend": "full_stack_developer",
    "front end": "frontend_developer",
    "front-end": "frontend_developer",
    "frontend developer": "frontend_developer",
    "ui developer": "frontend_developer",
}


def normalize_role(role: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "_", role.strip().lower())
    return normalized.strip("_")


def resolve_role(role: str | None) -> str | None:
    if not role:
        return None

    trimmed = role.strip().lower()
    if not trimmed:
        return None

    if trimmed in ROLE_ALIASES:
        return ROLE_ALIASES[trimmed]

    normalized = normalize_role(trimmed)
    if normalized in ROLE_SKILL_PACKS:
        return normalized

    if normalized in ROLE_ALIASES:
        return ROLE_ALIASES[normalized]

    return None


def has_role_pack(role: str | None) -> bool:
    return resolve_role(role) is not None


def get_supported_roles() -> list[str]:
    return sorted(ROLE_SKILL_PACKS)


def get_searchable_roles() -> list[str]:
    searchable = set(ROLE_SKILL_PACKS) | set(ROLE_ALIASES)
    return sorted(searchable)


def get_skill_keywords(role: str | None = None) -> set[str]:
    if role is None:
        return set(BASE_SKILL_KEYWORDS)

    canonical_role = resolve_role(role)
    role_pack = ROLE_SKILL_PACKS.get(canonical_role, set())
    return set(BASE_SKILL_KEYWORDS) | set(role_pack)
