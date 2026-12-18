import smtplib
import os
import ssl
from email.message import EmailMessage


def send_reset_email(email, reset_link):
    sender = os.environ["MAIL_EMAIL"]
    password = os.environ["MAIL_PASSWORD"]

    message = EmailMessage()

    message["Subject"] = "Password Reset"
    message["From"] = sender
    message["To"] = email

    message.set_content(
        "Click the following link to reset your password:\n"
        + reset_link
        + "\nThis link expires after 15 minutes."
    )

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        print("Connected")

        server.ehlo()
        print("EHLO OK")

        server.starttls(context=ssl.create_default_context())
        print("TLS OK")

        server.ehlo()
        server.login(sender, password)
        print("Login OK")

        server.send_message(message)
        print("Email sent successfully")