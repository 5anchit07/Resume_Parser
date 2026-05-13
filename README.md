# Resume Screening & Hiring Pipeline

A real-world FastAPI + Celery resume screening system using RabbitMQ and Redis.

## What it does

- Upload resumes as PDF/DOCX files
- Process resumes asynchronously with Celery workers
- Extract candidate information from resumes
- Match resume skills against job descriptions
- Rank candidates by score
- Detect duplicate resumes using email, phone, or file hash
- Support bulk ZIP resume upload
- Generate reports asynchronously
- Send notifications via async email tasks

## Architecture

- FastAPI for REST APIs and file upload
- RabbitMQ for task queues
- Redis for Celery result backend
- SQLModel / SQLite for metadata storage
- Separate Celery queues:
  - `resume_queue`
  - `matching_queue`
  - `email_queue`
  - `report_queue`
- Modular services:
  - `app/services/parser_service.py` - Resume text extraction
  - `app/services/scoring_service.py` - Skill matching logic
  - `app/services/email_service.py` - SMTP email connector

## Setup

1. Create and activate a virtual environment

```powershell
cd C:\Users\KIIT\Desktop\fastapi
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Start RabbitMQ and Redis

```powershell
docker compose up -d
```

3. Configure email (optional, for real notifications)

Edit `.env` and add your SMTP settings:

```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

For Gmail, enable 2FA and generate an app password.

4. Start the FastAPI app

```powershell
uvicorn main:app --reload
```

5. Start the Celery worker

```powershell
celery -A celery_app worker --loglevel=info -Q resume_queue,matching_queue,email_queue,report_queue
```

> On Windows, if you see semaphore permission errors, use:
>
> ```powershell
> celery -A celery_app worker --loglevel=info --pool=solo -Q resume_queue,matching_queue,email_queue,report_queue
> ```

## API Endpoints

### Create a job description

```http
POST /jobs
```

Body example:

```json
{
  "title": "Backend Developer",
  "description": "Looking for Python, FastAPI, Docker, Redis, AWS",
  "required_skills": ["python", "fastapi", "docker", "redis", "aws"]
}
```

### Upload a resume

```http
POST /resumes/upload
```

Form fields:
- `file`: resume PDF or DOCX
- `job_id` (optional)
- `recruiter_email` (optional)

### Check resume status

```http
GET /resumes/{resume_id}
```

### Upload a ZIP of resumes

```http
POST /resumes/bulk-upload
```

### Get candidate ranking for a job

```http
GET /jobs/{job_id}/ranking
```

### Generate a job report

```http
POST /jobs/{job_id}/report
```

## Example curl commands

Create a job:

```powershell
curl -X POST "http://127.0.0.1:8000/jobs" -H "Content-Type: application/json" -d "{\"title\":\"Backend Developer\",\"description\":\"Python FastAPI Docker Redis AWS\"}"
```

Upload a resume:

```powershell
curl -X POST "http://127.0.0.1:8000/resumes/upload" -F "file=@resume.pdf" -F "job_id=1" -F "recruiter_email=recruiter@example.com"
```

Check resume status:

```powershell
curl "http://127.0.0.1:8000/resumes/1"
```

Get ranking:

```powershell
curl "http://127.0.0.1:8000/jobs/1/ranking"
```

Generate report:

```powershell
curl -X POST "http://127.0.0.1:8000/jobs/1/report"
```

## Notes

- `app/core/celery.py` configures the broker, backend, and queues.
- `app/celery_tasks/` contains the background resume parsing, matching, email, and report tasks.
- `app/services/` contains parser and scoring logic.
- `app/services/email_service.py` provides a reusable SMTP connector with session management.
- `app/models/` defines the data schema and SQLite persistence.
