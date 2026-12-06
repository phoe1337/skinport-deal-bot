import smtplib
import os

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

EMAIL_FROM = os.getenv("EMAIL_FROM")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_TO = os.getenv("EMAIL_TO")


def send_email(message):

    print("EMAIL: preparing")

    msg = EmailMessage()

    msg["Subject"] = "Skinport Deal Digest"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO

    msg.set_content(message)

    print("EMAIL: connecting")

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465
    ) as smtp:

        smtp.login(
            EMAIL_FROM,
            EMAIL_PASSWORD
        )

        print("EMAIL: logged in")

        smtp.send_message(msg)

        print("EMAIL: sent successfully")
