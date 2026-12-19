from controllers import recruiter_applicant_controller
from controllers import recruiter_listing_controller
from controllers import admin_controller
import os
from controllers import notification_controller
import secrets
from pathlib import Path
from flask import Flask, request

from controllers import auth_controller
from controllers import student_controller
from controllers import recruiter_controller
from controllers import listing_controller
from controllers import application_controller

from database import initialize
from helpers import page


ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data"

DATA.mkdir(exist_ok=True)
app = Flask(__name__, template_folder="views", static_folder="static")

# Database

app.config["DB_PATH"] = DATA / "portal.db"

initialize(app.config["DB_PATH"])


# CV Uploads Folder

app.config["UPLOADS"] = DATA / "Uploads"

app.config["UPLOADS"].mkdir(exist_ok=True)


# HTML Pages

# Session Configuration

secret_file = DATA / "session.key"

if not secret_file.exists():
    secret_file.write_text(
        secrets.token_hex(32),
        encoding="utf-8"
    )

app.secret_key = secret_file.read_text(encoding="utf-8")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_HTTPONLY"] = True

app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("HTTPS_ENABLED") == "1"
)

app.config["PERMANENT_SESSION_LIFETIME"] = 3600



# CSS Files


# Controllers

app.register_blueprint(auth_controller.router)

app.register_blueprint(student_controller.router)

app.register_blueprint(recruiter_controller.router)

app.register_blueprint(listing_controller.router)

app.register_blueprint(application_controller.router)

app.register_blueprint(notification_controller.router)

app.register_blueprint(recruiter_listing_controller.router)

app.register_blueprint(recruiter_applicant_controller.router)

app.register_blueprint(admin_controller.router)
# Home Page

@app.get("/")
def home():
    return page(request, "home.html")

# Run Project

import webbrowser
from threading import Timer

if __name__ == "__main__":

    if os.environ.get("HTTPS_ENABLED") == "1":
        app.run(
            host="127.0.0.1",
            port=8000,
            ssl_context="adhoc"
        )

    else:
        Timer(2, lambda: webbrowser.open(
            "http://127.0.0.1:8000"
        )).start()

        app.run(host="127.0.0.1", port=8000)