import os
import secrets
import webbrowser

from pathlib import Path
from threading import Timer
from tempfile import mkdtemp
from flask import Flask, request

from config import DevelopmentConfig, TestingConfig, ProductionConfig

from controllers import auth_controller
from controllers import student_controller
from controllers import recruiter_controller
from controllers import listing_controller
from controllers import application_controller
from controllers import notification_controller
from controllers import recruiter_listing_controller
from controllers import recruiter_applicant_controller
from controllers import admin_controller

from database import initialize
from helpers import page

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def create_app(config_name="Development"):

    app = Flask(__name__, template_folder="views", static_folder="static")

    if config_name == "Development":
        app.config.from_object(DevelopmentConfig)
        data_folder = DATA

    elif config_name == "Testing":
        app.config.from_object(TestingConfig)
        data_folder = Path(mkdtemp())

    elif config_name == "Production":
        app.config.from_object(ProductionConfig)
        data_folder = Path(os.environ.get("PRODUCTION_DATA", DATA / "production"))

    else:
        raise ValueError("Invalid configuration")

    data_folder.mkdir(parents=True, exist_ok=True)

    app.config["DB_PATH"] = data_folder / "portal.db"
    initialize(app.config["DB_PATH"])

    app.config["UPLOADS"] = data_folder / "Uploads"
    app.config["UPLOADS"].mkdir(exist_ok=True)

    if config_name == "Testing":
        app.secret_key = secrets.token_hex(32)

    elif config_name == "Production":
        app.secret_key = os.environ["SECRET_KEY"]

    else:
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
        config_name == "Production"
        or (
            config_name == "Development"
            and os.environ.get("HTTPS_ENABLED") == "1"
        )
    )

    app.config["PERMANENT_SESSION_LIFETIME"] = 3600

    app.register_blueprint(auth_controller.router)
    app.register_blueprint(student_controller.router)
    app.register_blueprint(recruiter_controller.router)
    app.register_blueprint(listing_controller.router)
    app.register_blueprint(application_controller.router)
    app.register_blueprint(notification_controller.router)
    app.register_blueprint(recruiter_listing_controller.router)
    app.register_blueprint(recruiter_applicant_controller.router)
    app.register_blueprint(admin_controller.router)

    @app.get("/")
    def home():
        return page(request, "home.html")

    return app

if __name__ == "__main__":

    app = create_app(os.environ.get("APP_CONFIG", "Development"))

    if os.environ.get("HTTPS_ENABLED") == "1":
        app.run(
            host="127.0.0.1",
            port=8000,
            ssl_context="adhoc",
            use_reloader=False
        )

    else:
        Timer(2, lambda: webbrowser.open(
            "http://127.0.0.1:8000"
        )).start()

        app.run(
            host="127.0.0.1",
            port=8000,
            use_reloader=False
        )