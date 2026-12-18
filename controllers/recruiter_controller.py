from flask import Blueprint, request, current_app, abort
from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash

from models import recruiter, company_profile


router = Blueprint("recruiter", __name__, url_prefix="/recruiter")


@router.get("/company")
def company_page():
    recruiter_id = require_role(request, "Recruiter")

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None:
            abort(404, "Recruiter not found")

        company = company_profile.find(
            db,
            record["CompanyId"]
        )

    return page(
        request,
        "company.html",
        company=company
    )


@router.post("/company")
def update_company():
    name = request.form.get("name", "")
    description = request.form.get("description", "")
    website = request.form.get("website", "")
    contact = request.form.get("contact", "")
    csrf = request.form.get("csrf", "")

    recruiter_id = require_role(request, "Recruiter")

    check_csrf(request, csrf)

    try:
        with connect(current_app.config["DB_PATH"]) as db:

            record = recruiter.find(db, recruiter_id)

            if record is None:
                abort(404, "Recruiter not found")

            company_profile.save(
                db,
                record,
                name.strip(),
                description.strip(),
                website.strip(),
                contact.strip()
            )

        flash(request, "Company profile saved successfully")

    except ValueError as error:
        flash(request, str(error))

    return redirect("/recruiter/company")