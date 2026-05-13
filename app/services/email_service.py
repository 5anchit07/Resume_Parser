import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from app.core.config import SMTP_FROM_EMAIL, SMTP_PASSWORD, SMTP_PORT, SMTP_SERVER, SMTP_USERNAME


class EmailConnector:
    def __init__(self):
        self.server = SMTP_SERVER
        self.port = SMTP_PORT
        self.username = SMTP_USERNAME
        self.password = SMTP_PASSWORD
        self.from_email = SMTP_FROM_EMAIL
        self._session: Optional[smtplib.SMTP] = None

    def _create_session(self) -> smtplib.SMTP:
        """Create and return a new SMTP session."""
        session = smtplib.SMTP(self.server, self.port)
        session.starttls()
        session.login(self.username, self.password)
        return session

    def _get_session(self) -> smtplib.SMTP:
        """Get or create SMTP session."""
        if self._session is None:
            self._session = self._create_session()
        return self._session

    def _close_session(self):
        """Close the SMTP session."""
        if self._session:
            try:
                self._session.quit()
            except:
                pass
            self._session = None

    def send_email(self, to: str, subject: str, body: str) -> dict:
        """
        Send an email.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body text

        Returns:
            dict: Result with sent status and details
        """
        if not self.username or not self.password:
            return {
                "recipient": to,
                "subject": subject,
                "body": body,
                "sent": False,
                "error": "SMTP not configured"
            }

        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to
            msg['Subject'] = subject

            # Add body
            msg.attach(MIMEText(body, 'plain'))

            # Send email
            session = self._get_session()
            session.sendmail(self.from_email, to, msg.as_string())

            return {
                "recipient": to,
                "subject": subject,
                "body": body,
                "sent": True,
                "error": None
            }

        except Exception as e:
            # Reset session on error
            self._close_session()
            return {
                "recipient": to,
                "subject": subject,
                "body": body,
                "sent": False,
                "error": str(e)
            }

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - close session."""
        self._close_session()


# Global connector instance for reuse
_email_connector = None

def get_email_connector() -> EmailConnector:
    """Get or create the global email connector instance."""
    global _email_connector
    if _email_connector is None:
        _email_connector = EmailConnector()
    return _email_connector

def send_email_notification(to: str, subject: str, body: str) -> dict:
    """
    Convenience function to send email notification.

    Args:
        to: Recipient email
        subject: Email subject
        body: Email body

    Returns:
        dict: Send result
    """
    with get_email_connector() as connector:
        return connector.send_email(to, subject, body)
