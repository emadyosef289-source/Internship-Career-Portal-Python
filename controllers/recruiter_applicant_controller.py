from flask import Blueprint, request, abort, send_file
from repositories import application_repository
from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = Blueprint(
    "recruiter_applicants",
    __name__,
    url_prefix="/recruiter"
)


@router.get("/listings/<int:listing_id>/applicants")
def applicants(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    try:
        listing, applications = application_repository.get_applicants(
            recruiter_id, listing_id
        )

    except LookupError:
        abort(404, "Recruiter not found")

    if listing is None:
        abort(404, "Listing not found")

    return page(
        request,
        "applicants.html",
        listing=listing,
        applications=applications,
        statuses=application_repository.STATUSES
    )


@router.get("/applications/<int:application_id>/cv")
def applicant_cv(application_id):

    recruiter_id = require_role(request, "Recruiter")

    try:
        applied, path = application_repository.download_cv(
            recruiter_id, application_id
        )

    except LookupError:
        abort(404, "Recruiter not found")

    if applied is None:
        abort(404, "Application not found")

    if path is None:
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

    try:
        listing_id = application_repository.set_status(
            recruiter_id, application_id, status
        )

    except LookupError:
        abort(404, "Recruiter not found")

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

    try:
        application_repository.schedule(
            recruiter_id,
            application_id,
            request.form.get("date", ""),
            request.form.get("time", ""),
            request.form.get("mode", ""),
            request.form.get("location", ""),
            request.form.get("notes", "")
        )

    except LookupError:
        abort(403)

    except ValueError as error:
        flash(request, str(error))
        return redirect("/recruiter/listings")

    flash(request, "Interview scheduled successfully")

    return redirect("/recruiter/listings")