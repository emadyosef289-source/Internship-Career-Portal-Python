import sqlite3

from flask import Blueprint, request, current_app

from database import connect
from models import application, notification

from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = Blueprint("applications", __name__, url_prefix="/applications")


@router.get("")
def index():

    student_id = require_role(request, "Student")

    with connect(current_app.config["DB_PATH"]) as db:

        applications = application.get_all(
            db,
            student_id
        )

    return page(
        request,
        "applications.html",
        applications=applications
    )


@router.post("/apply/<int:listing_id>")
def apply(listing_id):

    cover_note = request.form.get("cover_note", "")
    csrf = request.form.get("csrf", "")

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    try:

        with connect(current_app.config["DB_PATH"]) as db:

            application.apply(
                db,
                student_id,
                listing_id,
                cover_note.strip()
            )

            recruiters = db.execute("""
                SELECT r.RecruiterId, i.Title
                FROM Recruiters r
                JOIN InternshipListings i
                    ON r.CompanyId = i.CompanyId
                WHERE i.ListingId = ?
            """, (listing_id,)).fetchall()

            for item in recruiters:

                notification.create(
                    db,
                    item["RecruiterId"],
                    f"New application for {item['Title']}"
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


@router.post("/<int:application_id>/withdraw")
def withdraw(application_id):

    csrf = request.form.get("csrf", "")

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:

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