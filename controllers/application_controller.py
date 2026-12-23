from flask import Blueprint, request
from repositories import application_repository
from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = Blueprint(
    "applications", __name__, url_prefix="/applications"
)


@router.get("")
def index():

    student_id = require_role(request, "Student")

    status = request.args.get("status", "")

    applications = application_repository.get_all(
        student_id
    )

    if status:
        applications = [
            a for a in applications
            if a["Status"] == status
        ]

    return page(
        request,
        "applications.html",
        applications=applications,
        status=status
    )


@router.post("/apply/<int:listing_id>")
def apply(listing_id):

    cover_note = request.form.get("cover_note", "")
    csrf = request.form.get("csrf", "")

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    try:
        application_repository.apply(
            student_id,
            listing_id,
            cover_note.strip()
        )

        flash(request, "Application submitted successfully")

    except ValueError as error:
        flash(request, str(error))

    return redirect("/applications")


@router.post("/<int:application_id>/withdraw")
def withdraw(application_id):

    csrf = request.form.get("csrf", "")

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    success = application_repository.withdraw(
        student_id, application_id
    )

    if success:
        flash(request, "Application withdrawn successfully")

    else:
        flash(request, "Unable to withdraw application")

    return redirect("/applications")