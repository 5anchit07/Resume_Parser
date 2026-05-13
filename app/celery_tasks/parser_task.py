from celery.utils.log import get_task_logger

from app.core.celery import app
from app.models.database import get_session
from app.models.schema import Resume, ResumeStatus
from app.services.parser_service import extract_text_from_file, hash_file, parse_candidate_info
from app.celery_tasks.matching_task import match_resume
from app.celery_tasks.email_task import send_notification
from sqlmodel import select
from sqlalchemy import or_

logger = get_task_logger(__name__)


@app.task(
    bind=True,
    name="app.celery_tasks.parser_task.parse_resume",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def parse_resume(self, resume_id: int):
    with get_session() as session:
        resume = session.get(Resume, resume_id)
        if not resume:
            raise ValueError(f"Resume {resume_id} not found")

        resume.status = ResumeStatus.PROCESSING
        session.add(resume)
        session.commit()

        try:
            text = extract_text_from_file(resume.filepath)
            info = parse_candidate_info(text)
            file_hash = hash_file(resume.filepath)

            duplicate = session.exec(
                select(Resume)
                .where(Resume.id != resume.id)
                .where(
                    or_(
                        Resume.email == info.get("email"),
                        Resume.phone == info.get("phone"),
                        Resume.file_hash == file_hash,
                    )
                )
            ).first()

            resume.parsed_text = text
            resume.name = info.get("name")
            resume.email = info.get("email")
            resume.phone = info.get("phone")
            resume.skills = info.get("skills")
            resume.experience = info.get("experience")
            resume.education = info.get("education")
            resume.file_hash = file_hash
            resume.duplicate_of = duplicate.id if duplicate else None
            resume.status = ResumeStatus.COMPLETED
            resume.error = None
            session.add(resume)
            session.commit()

            if resume.job_id:
                match_resume.apply_async(args=[resume.id], queue="matching_queue")

            if resume.recruiter_email:
                message = f"Resume #{resume.id} has been processed. Score: {resume.score or 0}%"
                send_notification.apply_async(
                    args=[resume.recruiter_email, "Resume Processed", message],
                    queue="email_queue",
                )

            return {
                "resume_id": resume.id,
                "status": resume.status,
                "duplicate_of": resume.duplicate_of,
            }
        except Exception as exc:
            resume.status = ResumeStatus.FAILED
            resume.error = str(exc)
            session.add(resume)
            session.commit()
            logger.exception("Failed to parse resume %s", resume_id)
            raise
