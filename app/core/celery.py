from celery import Celery
from kombu import Exchange, Queue

from .config import BROKER_URL, RESULT_BACKEND

app = Celery("resume_pipeline", broker=BROKER_URL, backend=RESULT_BACKEND)
app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    result_expires=3600,
    task_default_queue="resume_queue",
    task_default_exchange="default",
    task_default_exchange_type="direct",
    task_default_routing_key="resume_queue",
    task_queues=[
        Queue("resume_queue", Exchange("resume_queue"), routing_key="resume_queue"),
        Queue("matching_queue", Exchange("matching_queue"), routing_key="matching_queue"),
        Queue("email_queue", Exchange("email_queue"), routing_key="email_queue"),
        Queue("report_queue", Exchange("report_queue"), routing_key="report_queue"),
    ],
    task_routes={
        "app.celery_tasks.parser_task.parse_resume": {"queue": "resume_queue", "routing_key": "resume_queue"},
        "app.celery_tasks.matching_task.match_resume": {"queue": "matching_queue", "routing_key": "matching_queue"},
        "app.celery_tasks.email_task.send_notification": {"queue": "email_queue", "routing_key": "email_queue"},
        "app.celery_tasks.report_task.generate_report": {"queue": "report_queue", "routing_key": "report_queue"},
    },
)
