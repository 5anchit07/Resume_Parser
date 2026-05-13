from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlmodel import select

from app.models.database import get_session
from app.models.schema import JobDescription, Resume
from app.services.scoring_service import extract_required_skills
from app.celery_tasks.report_task import generate_report

router = APIRouter(prefix="/jobs", tags=["jobs"])


class JobCreateRequest(BaseModel):
    title: str
    description: str
    required_skills: Optional[List[str]] = None


class JobResponse(BaseModel):
    job_id: int
    title: str
    description: str
    required_skills: List[str]


class CandidateRankResponse(BaseModel):
    resume_id: int
    name: Optional[str]
    email: Optional[str]
    score: Optional[float]
    skills: Optional[List[str]]
    duplicate_of: Optional[int]


@router.post("/", response_model=JobResponse)
def create_job(job_request: JobCreateRequest):
    required_skills = job_request.required_skills or extract_required_skills(job_request.description)
    with get_session() as session:
        job = JobDescription(
            title=job_request.title,
            description=job_request.description,
            required_skills=required_skills,
        )
        session.add(job)
        session.commit()
        session.refresh(job)

    return JobResponse(
        job_id=job.id,
        title=job.title,
        description=job.description,
        required_skills=job.required_skills or [],
    )


@router.get("/{job_id}/ranking", response_model=List[CandidateRankResponse])
def get_job_ranking(job_id: int):
    with get_session() as session:
        job = session.get(JobDescription, job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        statement = select(Resume).where(Resume.job_id == job_id).order_by(Resume.score.desc())
        results = session.exec(statement).all()

    return [
        CandidateRankResponse(
            resume_id=resume.id,
            name=resume.name,
            email=resume.email,
            score=resume.score,
            skills=resume.skills,
            duplicate_of=resume.duplicate_of,
        )
        for resume in results
    ]


@router.post("/{job_id}/report")
def create_job_report(job_id: int):
    generate_report.apply_async(args=[job_id], queue="report_queue")
    return {"message": "Report generation enqueued", "job_id": job_id}
