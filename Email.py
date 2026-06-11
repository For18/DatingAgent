import smtplib
from email.message import EmailMessage
from typing import Final
import os

DEFAULT_EMAIL: Final = os.environ.get("GOOGLE_APP_EMAIL")
GOOGLE_APP_PASSWORD: Final = os.environ.get("GOOGLE_APP_PASSWORD")

if not GOOGLE_APP_PASSWORD:
    raise ValueError("GOOGLE_APP_PASSWORD env variable not set")

def send_email(
    to: str,
    content: str,
    cc: list[str],
    subject: str = "Date Suggestion",
    sender: str = DEFAULT_EMAIL,
    password: str = GOOGLE_APP_PASSWORD,
):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = to
    msg['Cc'] = ','.join(cc)
    msg.set_content(content)

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)
