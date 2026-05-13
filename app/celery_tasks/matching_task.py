from celery.utils.log import get_task_logger

from app.core.celery import app
from app.models.database import get_session
from app.models.schema import JobDescription, Resume
from app.services.scoring_service import calculate_score

logger = get_task_logger(__name__)


@app.task(
    bind=True,
    name="app.celery_tasks.matching_task.match_resume",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 2},
)
def match_resume(self, resume_id: int):
    with get_session() as session:
        resume = session.get(Resume, resume_id)
        if not resume:
            raise ValueError(f"Resume {resume_id} not found")

        if not resume.job_id:
            logger.info("Resume %s has no job assigned, skipping matching", resume_id)
            return

        job = session.get(JobDescription, resume.job_id)
        if not job:
            raise ValueError(f"Job {resume.job_id} not found")

        resume_skills = resume.skills or []
        required_skills = job.required_skills or []
        score = calculate_score(resume_skills, required_skills)
        resume.score = score
        session.add(resume)
        session.commit()

        logger.info("Resume %s matched to job %s with score %s", resume_id, job.id, score)
        return {"resume_id": resume_id, "score": score}
