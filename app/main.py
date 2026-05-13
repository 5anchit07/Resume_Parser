from fastapi import FastAPI

from app.api.jobs import router as jobs_router
from app.api.resume import router as resume_router
from app.models.database import init_db

app = FastAPI(title="Resume Screening Pipeline")
app.include_router(resume_router)
app.include_router(jobs_router)


@app.on_event("startup")
def on_startup():
    init_db()
