import hashlib
import re
from pathlib import Path

import docx
import pdfplumber

from .scoring_service import extract_skills_from_text


def hash_file(path: Path | str) -> str:
    path = Path(path)
    sha256 = hashlib.sha256()
    with path.open("rb") as file_obj:
        while chunk := file_obj.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest()


def extract_text_from_file(path: Path | str) -> str:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        with pdfplumber.open(path) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    if suffix == ".docx":
        document = docx.Document(path)
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    raise ValueError(f"Unsupported resume file type: {suffix}")


def parse_candidate_info(text: str) -> dict:
    email = _extract_email(text)
    phone = _extract_phone(text)
    name = _extract_name(text)
    skills = extract_skills_from_text(text)
    experience = _extract_experience(text)
    education = _extract_education(text)
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "experience": experience,
        "education": education,
    }


def _extract_email(text: str) -> str | None:
    match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    return match.group(0).lower() if match else None


def _extract_phone(text: str) -> str | None:
    match = re.search(r"(?:\+\d{1,3}[ \-])?(?:\d{10}|\d{3}[ \-]\d{3}[ \-]\d{4})", text)
    return match.group(0) if match else None


def _extract_name(text: str) -> str | None:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:8]:
        if not re.search(r"\b(email|phone|mobile|cv|resume)\b", line, re.I):
            if "@" not in line and not re.search(r"\d{3}", line):
                return line.strip()
    return None


def _extract_experience(text: str) -> str | None:
    match = re.search(r"(\d+\+?\s+years?)", text, re.I)
    return match.group(0) if match else None


def _extract_education(text: str) -> str | None:
    degrees = ["bachelor", "master", "mba", "phd", "diploma", "engineering"]
    for degree in degrees:
        match = re.search(rf"\b{degree}\b[\w\s,\.]*", text, re.I)
        if match:
            return match.group(0).strip()
    return None
