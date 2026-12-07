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

    print("EMAIL_FROM EXISTS:", EMAIL_FROM is not None)
    print("EMAIL_PASSWORD EXISTS:", EMAIL_PASSWORD is not None)
    print("EMAIL_TO EXISTS:", EMAIL_TO is not None)

    if not EMAIL_FROM:
        raise Exception("EMAIL_FROM missing")

    if not EMAIL_PASSWORD:
        raise Exception("EMAIL_PASSWORD missing")

    if not EMAIL_TO:
        raise Exception("EMAIL_TO missing")

    print("EMAIL_FROM:", EMAIL_FROM)
    print("EMAIL_TO:", EMAIL_TO)

    msg = EmailMessage()

    msg["Subject"] = "Skinport Deal Digest"
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO

    msg.set_content(message)

    for attempt in range(3):

        try:

            print(f"EMAIL ATTEMPT {attempt + 1}")

            with smtplib.SMTP_SSL(
                "smtp.gmail.com",
                465
            ) as smtp:

                print("CONNECTED TO GMAIL")

                smtp.login(
                    EMAIL_FROM,
                    EMAIL_PASSWORD
                )

                print("GMAIL LOGIN OK")

                smtp.send_message(msg)

                print("EMAIL SENT")

                return

        except Exception as e:

            print("EMAIL ERROR:", str(e))

            if attempt < 2:
                time.sleep(10)
            else:
                raise
