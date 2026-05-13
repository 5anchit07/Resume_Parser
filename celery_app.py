# Celery app entry point for running workers
from app.core.celery import app

# Celery CLI expects a `celery` attribute by default
celery = app

# Import tasks to register them with Celery
import app.celery_tasks.parser_task
import app.celery_tasks.matching_task
import app.celery_tasks.email_task
import app.celery_tasks.report_task

if __name__ == "__main__":
    app.start()
