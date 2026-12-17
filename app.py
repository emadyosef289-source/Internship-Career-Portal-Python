import secrets
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from controllers import auth_controller
from controllers import student_controller
from controllers import recruiter_controller
from controllers import listing_controller
from controllers import application_controller

from database import initialize
from helpers import page

import uvicorn


ROOT = Path(__file__).resolve().parent

DATA = ROOT / "data"

DATA.mkdir(exist_ok=True)

app = FastAPI(title="Internship Career Portal")


# Database

app.state.db_path = DATA / "portal.db"

initialize(app.state.db_path)


# CV Uploads Folder

app.state.uploads = DATA / "Uploads"

app.state.uploads.mkdir(exist_ok=True)


# HTML Pages

app.state.templates = Jinja2Templates(
    directory=str(ROOT / "views")
)


# Session Configuration

secret_file = DATA / "session.key"

if not secret_file.exists():
    secret_file.write_text(
        secrets.token_hex(32),
        encoding="utf-8"
    )

app.add_middleware(
    SessionMiddleware,
    secret_key=secret_file.read_text(encoding="utf-8"),
    same_site="lax",
    max_age=3600
)


# CSS Files

app.mount(
    "/static",
    StaticFiles(directory=str(ROOT / "static")),
    name="static"
)


# Controllers

app.include_router(auth_controller.router)

app.include_router(student_controller.router)

app.include_router(recruiter_controller.router)

app.include_router(listing_controller.router)

app.include_router(application_controller.router)


# Home Page

@app.get("/")
def home(request: Request):
    return page(request, "home.html")


# Run Project

import webbrowser
from threading import Timer

if __name__ == "__main__":

    Timer(2, lambda: webbrowser.open(
        "http://127.0.0.1:8000"
    )).start()

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )