from notifier import send_email


def scan():

    send_email(
        """
Skinport Bot Test

Ha ezt megkapod, akkor a Gmail küldés működik és a GitHub Secrets is rendben vannak.
        """
    )

    print("TEST EMAIL SENT SUCCESSFULLY")


if __name__ == "__main__":
    try:
        scan()

    except Exception as e:
        print("ERROR:", e)
        raise
