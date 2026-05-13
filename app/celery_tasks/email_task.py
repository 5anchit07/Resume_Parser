from celery.utils.log import get_task_logger

from app.core.celery import app
from app.services.email_service import send_email_notification

logger = get_task_logger(__name__)


@app.task(
    bind=True,
    name="app.celery_tasks.email_task.send_notification",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def send_notification(self, recipient: str, subject: str, body: str):
    try:
        result = send_email_notification(recipient, subject, body)

        if result["sent"]:
            logger.info("Email sent successfully to %s", recipient)
            return result

        error = result.get("error", "Unknown error")
        logger.warning("Failed to send email to %s: %s", recipient, error)

        if error == "SMTP not configured":
            # The application can still operate without SMTP configured.
            return result

        raise Exception(f"Email send failed: {error}")

    except Exception as exc:
        logger.exception("Failed to send email to %s", recipient)
        raise self.retry(exc=exc)
