import smtplib
from email.message import EmailMessage
from typing import Final
import os
from loguru import logger

GOOGLE_APP_EMAIL: Final = os.environ.get("GOOGLE_APP_EMAIL")
GOOGLE_APP_PASSWORD: Final = os.environ.get("GOOGLE_APP_PASSWORD")

if not GOOGLE_APP_PASSWORD:
    raise ValueError("GOOGLE_APP_PASSWORD env variable not set")
if not GOOGLE_APP_EMAIL:
    raise ValueError("GOOGLE_APP_EMAIL env variable not set")

def send_email(
    reciever_address: str,
    content: str,
    cc: list[str] = [],
    subject: str = "Date Suggestion",
    sender: str = GOOGLE_APP_EMAIL,
    password: str = GOOGLE_APP_PASSWORD,
) -> bool:
    """
    Sends an email with the given data.
    Should be used when contacting a candidate
    If the user provides their email you should include them in the cc so they can track progress

    Returns boolean for action success
    """

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = sender
    msg['To'] = reciever_address
    msg['Cc'] = ','.join(cc)
    msg.set_content(content)

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        try:
            logger.info("Attempting to log in to the email server.")
            smtp.login(sender, password)
        except smtplib.SMTPAuthenticationError:
            logger.error("Failed to authenticate with the email server. Login credentials may be incorrect.")
        try:
            logger.debug(f"Attempting to send email to {reciever_address}")
            smtp.send_message(msg)
            return True
        except smtplib.SMTPRecipientsRefused:
            logger.error("Failed to send email. The recipient address is invalid.")

    return False
