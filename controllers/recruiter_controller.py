from fastapi import APIRouter, Request, Form, HTTPException

from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash

from models import recruiter, company_profile


router = APIRouter(prefix="/recruiter")


@router.get("/company")
def company_page(request: Request):

    recruiter_id = require_role(request, "Recruiter")

    with connect(request.app.state.db_path) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None:
            raise HTTPException(404, "Recruiter not found")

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
def update_company(
    request: Request,
    name: str = Form(""),
    description: str = Form(""),
    website: str = Form(""),
    contact: str = Form(""),
    csrf: str = Form("")
):

    recruiter_id = require_role(request, "Recruiter")

    check_csrf(request, csrf)

    try:
        with connect(request.app.state.db_path) as db:

            record = recruiter.find(db, recruiter_id)

            if record is None:
                raise HTTPException(404, "Recruiter not found")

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