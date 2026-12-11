import smtplib
import os
import time

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_TO = os.getenv("EMAIL_TO")


def send_email(message):

    if not EMAIL_FROM:
        raise Exception("EMAIL_FROM missing")

    if not EMAIL_PASSWORD:
        raise Exception("EMAIL_PASSWORD missing")

    if not EMAIL_TO:
        raise Exception("EMAIL_TO missing")

    msg = EmailMessage()

    msg["Subject"] = "Skinport Deal Digest"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO

    msg.set_content(message)

    for attempt in range(3):

        try:

            with smtplib.SMTP_SSL(
                "smtp.gmail.com",
                465
            ) as smtp:

                smtp.login(
                    EMAIL_FROM,
                    EMAIL_PASSWORD
                )

                smtp.send_message(msg)

            return

        except Exception:

            if attempt < 2:
                time.sleep(10)
            else:
                raise
