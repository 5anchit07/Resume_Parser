import zipfile
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, EmailStr
from sqlmodel import select

from app.core.config import UPLOAD_DIR
from app.celery_tasks.parser_task import parse_resume
from app.celery_tasks.report_task import generate_report
from app.models.database import get_session
from app.models.schema import Resume, ResumeStatus

router = APIRouter(prefix="/resumes", tags=["resumes"])


class ResumeUploadResponse(BaseModel):
    resume_id: int
    status: str


class ResumeStatusResponse(BaseModel):
    resume_id: int
    filename: str
    status: str
    score: Optional[float] = None
    duplicate_of: Optional[int] = None
    error: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: Optional[List[str]] = None
    experience: Optional[str] = None
    education: Optional[str] = None


@router.post("/upload", response_model=ResumeUploadResponse)
def upload_resume(
    file: UploadFile = File(...),
    job_id: Optional[int] = Form(None),
    recruiter_email: Optional[EmailStr] = Form(None),
):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported.")

    target_path = UPLOAD_DIR / file.filename
    with target_path.open("wb") as buffer:
        buffer.write(file.file.read())

    with get_session() as session:
        resume = Resume(
            filename=file.filename,
            filepath=str(target_path),
            job_id=job_id,
            recruiter_email=str(recruiter_email) if recruiter_email else None,
        )
        session.add(resume)
        session.commit()
        session.refresh(resume)

    parse_resume.apply_async(args=[resume.id], queue="resume_queue")
    return ResumeUploadResponse(resume_id=resume.id, status=resume.status.value)


@router.post("/bulk-upload", response_model=List[ResumeUploadResponse])
def bulk_upload_resumes(
    archive: UploadFile = File(...),
    job_id: Optional[int] = Form(None),
    recruiter_email: Optional[EmailStr] = Form(None),
):
    if Path(archive.filename).suffix.lower() != ".zip":
        raise HTTPException(status_code=400, detail="Only ZIP archives are supported.")

    archive_path = UPLOAD_DIR / archive.filename
    with archive_path.open("wb") as buffer:
        buffer.write(archive.file.read())

    results: List[ResumeUploadResponse] = []
    with zipfile.ZipFile(archive_path, "r") as zf:
        for member in zf.namelist():
            if not member.lower().endswith((".pdf", ".docx")):
                continue
            extracted_path = UPLOAD_DIR / Path(member).name
            with extracted_path.open("wb") as out_file:
                out_file.write(zf.read(member))

            with get_session() as session:
                resume = Resume(
                    filename=Path(member).name,
                    filepath=str(extracted_path),
                    job_id=job_id,
                    recruiter_email=str(recruiter_email) if recruiter_email else None,
                )
                session.add(resume)
                session.commit()
                session.refresh(resume)

            parse_resume.apply_async(args=[resume.id], queue="resume_queue")
            results.append(ResumeUploadResponse(resume_id=resume.id, status=resume.status.value))

    return results


@router.get("/{resume_id}", response_model=ResumeStatusResponse)
def get_resume_status(resume_id: int):
    with get_session() as session:
        resume = session.get(Resume, resume_id)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")

    return ResumeStatusResponse(
        resume_id=resume.id,
        filename=resume.filename,
        status=resume.status.value,
        score=resume.score,
        duplicate_of=resume.duplicate_of,
        error=resume.error,
        name=resume.name,
        email=resume.email,
        phone=resume.phone,
        skills=resume.skills,
        experience=resume.experience,
        education=resume.education,
    )
