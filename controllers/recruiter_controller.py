from flask import Blueprint, request, abort
from repositories import recruiter_repository
from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = Blueprint("recruiter", __name__, url_prefix="/recruiter")


@router.get("/company")
def company_page():

    recruiter_id = require_role(request, "Recruiter")

    found, company = recruiter_repository.get_company(recruiter_id)

    if not found:
        abort(404, "Recruiter not found")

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
        saved = recruiter_repository.save_company(
            recruiter_id,
            name.strip(),
            description.strip(),
            website.strip(),
            contact.strip()
        )

        if not saved:
            abort(404, "Recruiter not found")

        flash(request, "Company profile saved successfully")

    except ValueError as error:
        flash(request, str(error))

    return redirect("/recruiter/company")