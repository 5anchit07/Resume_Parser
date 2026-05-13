import re

KNOWN_SKILLS = [
    "python",
    "fastapi",
    "django",
    "flask",
    "docker",
    "kubernetes",
    "redis",
    "aws",
    "sql",
    "postgresql",
    "mysql",
    "mongodb",
    "git",
    "ci/cd",
    "linux",
    "html",
    "css",
    "javascript",
    "react",
    "nodejs",
    "terraform",
    "azure",
]


def normalize_token(token: str) -> str:
    return token.strip().lower().replace(" ", "").replace("/", "")


def extract_skills_from_text(text: str) -> list[str]:
    normalized = text.lower()
    skills = set()
    for skill in KNOWN_SKILLS:
        token = normalize_token(skill)
        if re.search(rf"\b{re.escape(token)}\b", normalized):
            skills.add(skill)
    return sorted(skills)


def extract_required_skills(text: str) -> list[str]:
    normalized = text.lower()
    required = set()
    for skill in KNOWN_SKILLS:
        token = normalize_token(skill)
        if re.search(rf"\b{re.escape(token)}\b", normalized):
            required.add(skill)
    return sorted(required)


def calculate_score(resume_skills: list[str], jd_skills: list[str]) -> float:
    if not jd_skills:
        return 0.0
    resume_set = {normalize_token(skill) for skill in resume_skills}
    jd_set = {normalize_token(skill) for skill in jd_skills}
    matched = resume_set.intersection(jd_set)
    return round(len(matched) / len(jd_set) * 100, 2)
