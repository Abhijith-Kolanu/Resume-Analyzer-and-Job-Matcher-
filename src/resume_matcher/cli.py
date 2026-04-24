"""Command-line interface for Resume Analyzer & Job Matcher."""

from __future__ import annotations

import argparse

from .extractor import extract_resume_profile, read_text
from .matcher import match_resume_to_job
from .skill_bank import get_supported_roles


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Resume Analyzer & Job Matcher")
    parser.add_argument("--resume", help="Path to resume file (.txt or .pdf)")
    parser.add_argument("--job", help="Path to job description file (.txt or .pdf)")
    parser.add_argument(
        "--role",
        help="Optional target role (for role-specific skill packs)",
    )
    parser.add_argument(
        "--list-roles",
        action="store_true",
        help="Show available role names and exit",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.list_roles:
        print("Available roles:")
        for role in get_supported_roles():
            print(f"- {role}")
        return

    if not args.resume or not args.job:
        parser.error("Both --resume and --job are required unless --list-roles is used.")

    resume_text = read_text(args.resume)
    profile = extract_resume_profile(resume_text)
    result = match_resume_to_job(args.resume, args.job, role=args.role)

    print("\n=== Resume Analyzer & Job Matcher ===")
    if args.role:
        print(f"Target Role: {args.role}")
    print("\nExtracted Resume Profile:")
    print(f"Name: {profile.name or 'Not found'}")
    print(f"Email: {profile.email or 'Not found'}")
    print(f"Phone: {profile.phone or 'Not found'}")
    if profile.experience_years is not None:
        print(f"Experience: {profile.experience_years} years")
    else:
        print("Experience: Not found")
    if profile.education:
        print("Education Keywords: " + ", ".join(profile.education))
    else:
        print("Education Keywords: Not found")

    print(f"Match Score: {result.score}%")

    print("\nMatched Skills:")
    if result.matched_skills:
        for skill in sorted(result.matched_skills):
            print(f"- {skill}")
    else:
        print("- None")

    print("\nMissing Skills (Suggestions):")
    if result.missing_skills:
        for skill in sorted(result.missing_skills):
            print(f"- {skill}")
    else:
        print("- None. Great fit for this role!")


if __name__ == "__main__":
    main()
