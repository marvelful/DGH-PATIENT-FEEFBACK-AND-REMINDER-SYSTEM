import os
import smtplib
from email.mime.text import MIMEText
from typing import Tuple, Optional

try:
    from twilio.rest import Client as TwilioClient
except Exception:
    TwilioClient = None

# SMS via Twilio
_TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "AC7364a7087d38dc46748517bf9baa2e03")
_TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "c460ce484c965a4c20c532ec9acabfe1")
_TWILIO_FROM = os.environ.get("TWILIO_PHONE_NUMBER", "+237678574116")

_twilio_client = None
if TwilioClient and _TWILIO_ACCOUNT_SID and _TWILIO_ACCOUNT_SID != "AC7364a7087d38dc46748517bf9baa2e03":
    try:
        _twilio_client = TwilioClient(_TWILIO_ACCOUNT_SID, _TWILIO_AUTH_TOKEN)
    except Exception:
        _twilio_client = None


def send_sms(to_phone: str, message: str) -> Tuple[bool, str]:
    """Send an SMS. Returns (ok, provider_message_id_or_error)."""
    try:
        if _twilio_client:
            msg = _twilio_client.messages.create(body=message, from_=_TWILIO_FROM, to=to_phone)
            return True, getattr(msg, "sid", "")
        else:
            print(f"[DEV] SMS not configured. Would send to {to_phone}: {message}")
            return False, "twilio_not_configured"
    except Exception as e:
        return False, str(e)


# Email via SMTP
_SMTP_HOST = os.environ.get("SMTP_HOST")
_SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
_SMTP_USER = os.environ.get("SMTP_USER")
_SMTP_PASS = os.environ.get("SMTP_PASS")
_SMTP_FROM = os.environ.get("SMTP_FROM") or os.environ.get("SMTP_FROM_ADDRESS") or "no-reply@hospital.local"


def send_email(to_email: str, subject: str, body_text: str, body_html: Optional[str] = None) -> Tuple[bool, str]:
    """Send an email via SMTP. Returns (ok, message_or_error)."""
    try:
        if not _SMTP_HOST or not _SMTP_USER or not _SMTP_PASS:
            print(f"[DEV] Email not configured. Would send to {to_email}: {subject} -> {body_text}")
            return False, "smtp_not_configured"
        msg = MIMEText(body_html or body_text, "html" if body_html else "plain")
        msg["Subject"] = subject
        msg["From"] = _SMTP_FROM
        msg["To"] = to_email
        with smtplib.SMTP(_SMTP_HOST, _SMTP_PORT) as server:
            server.starttls()
            server.login(_SMTP_USER, _SMTP_PASS)
            server.sendmail(_SMTP_FROM, [to_email], msg.as_string())
        return True, "sent"
    except Exception as e:
        return False, str(e)