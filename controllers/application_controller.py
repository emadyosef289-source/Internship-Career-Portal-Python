import sqlite3

from fastapi import APIRouter, Request, Form

from database import connect
from models import application

from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = APIRouter(prefix="/applications")


@router.get("")
def index(request: Request):

    student_id = require_role(request, "Student")

    with connect(request.app.state.db_path) as db:

        applications = application.get_all(
            db,
            student_id
        )

    return page(
        request,
        "applications.html",
        applications=applications
    )


@router.post("/apply/{listing_id}")
def apply(
    request: Request,
    listing_id: int,
    cover_note: str = Form(""),
    csrf: str = Form("")
):

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    try:

        with connect(request.app.state.db_path) as db:

            application.apply(
                db,
                student_id,
                listing_id,
                cover_note.strip()
            )

        flash(
            request,
            "Application submitted successfully"
        )

    except ValueError as error:

        flash(request, str(error))

    except sqlite3.IntegrityError:

        flash(request, "Unable to submit application")

    return redirect("/applications")


@router.post("/{application_id}/withdraw")
def withdraw(
    request: Request,
    application_id: int,
    csrf: str = Form("")
):

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    with connect(request.app.state.db_path) as db:

        success = application.withdraw(
            db,
            student_id,
            application_id
        )

    if success:

        flash(
            request,
            "Application withdrawn successfully"
        )

    else:

        flash(
            request,
            "Unable to withdraw application"
        )

    return redirect("/applications")