from flask import Blueprint, request, current_app, abort, send_file
from models import interview
from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash

from models import recruiter, internship_listing, application


router = Blueprint(
    "recruiter_applicants",
    __name__,
    url_prefix="/recruiter"
)


@router.get("/listings/<int:listing_id>/applicants")
def applicants(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None or record["CompanyId"] is None:
            abort(404, "Recruiter not found")

        listing = internship_listing.find_for_company(
            db, record["CompanyId"], listing_id
        )

        if listing is None:
            abort(404, "Listing not found")

        applications = application.for_listing(
            db, record["CompanyId"], listing_id
        )

    return page(
        request,
        "applicants.html",
        listing=listing,
        applications=applications,
        statuses=application.STATUSES
    )


@router.get("/applications/<int:application_id>/cv")
def applicant_cv(application_id):

    recruiter_id = require_role(request, "Recruiter")

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None or record["CompanyId"] is None:
            abort(404, "Recruiter not found")

        applied = application.find_for_company(
            db, record["CompanyId"], application_id
        )

    if applied is None:
        abort(404, "Application not found")

    uploads = current_app.config["UPLOADS"].resolve()
    path = (uploads / applied["CVFilePath"]).resolve()

    if not path.is_relative_to(uploads) or not path.is_file():
        abort(404, "File not found")

    return send_file(
        path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=applied["CVFileName"]
    )


@router.post("/applications/<int:application_id>/status")
def update_application_status(application_id):

    recruiter_id = require_role(request, "Recruiter")

    status = request.form.get("status", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None or record["CompanyId"] is None:
            abort(404, "Recruiter not found")

        try:
            listing_id = application.set_status(
                db,
                record["CompanyId"],
                application_id,
                status
            )

        except ValueError as error:
            flash(request, str(error))
            return redirect("/recruiter/listings")

    flash(request, "Application status updated")

    return redirect(
        f"/recruiter/listings/{listing_id}/applicants"
    )
@router.post("/applications/<int:application_id>/interview")
def schedule_interview(application_id):

    recruiter_id = require_role(request, "Recruiter")

    check_csrf(request, request.form.get("csrf", ""))

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None or record["CompanyId"] is None:
            abort(403)

        try:
            interview.schedule(
                db,
                record["CompanyId"],
                application_id,
                request.form.get("date", ""),
                request.form.get("time", ""),
                request.form.get("mode", ""),
                request.form.get("location", ""),
                request.form.get("notes", "")
            )

        except ValueError as error:
            flash(request, str(error))
            return redirect("/recruiter/listings")

    flash(request, "Interview scheduled successfully")

    return redirect("/recruiter/listings")