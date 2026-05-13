import csv
from pathlib import Path

from app.core.celery import app
from app.core.config import REPORTS_DIR
from app.models.database import get_session
from app.models.schema import JobDescription, Resume


@app.task(name="app.celery_tasks.report_task.generate_report")
def generate_report(job_id: int):
    with get_session() as session:
        job = session.get(JobDescription, job_id)
        if not job:
            raise ValueError(f"Job {job_id} not found")

        resumes = session.query(Resume).filter(Resume.job_id == job_id).order_by(Resume.score.desc().nullslast()).all()
        filename = REPORTS_DIR / f"job_{job_id}_ranking.csv"
        with filename.open("w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Resume ID", "Name", "Email", "Score", "Skills", "Duplicate Of"])
            for resume in resumes:
                writer.writerow([
                    resume.id,
                    resume.name or "",
                    resume.email or "",
                    resume.score or 0,
                    ", ".join(resume.skills or []),
                    resume.duplicate_of or "",
                ])

        return {"job_id": job_id, "report_path": str(filename)}
