import smtplib
import os
import ssl
from email.message import EmailMessage


class EmailAdapter:

    def send(self, email, subject, content):
        raise NotImplementedError


class GmailAdapter(EmailAdapter):

    def send(self, email, subject, content):

        sender = os.environ["MAIL_EMAIL"]
        password = os.environ["MAIL_PASSWORD"]

        message = EmailMessage()

        message["Subject"] = subject
        message["From"] = sender
        message["To"] = email

        message.set_content(content)

        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:

            server.ehlo()
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
            server.login(sender, password)
            server.send_message(message)


def send_reset_email(email, reset_link):

    content = (
        "Click the following link to reset your password:\n"
        + reset_link
        + "\nThis link expires after 15 minutes."
    )

    adapter = GmailAdapter()

    adapter.send(email, "Password Reset", content)