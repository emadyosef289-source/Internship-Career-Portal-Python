from flask import Blueprint, request, current_app, abort

from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash

from models import recruiter, company_profile, internship_listing


router = Blueprint(
    "recruiter_listings",
    __name__,
    url_prefix="/recruiter"
)


def verified_company_id(db, recruiter_id):

    record = recruiter.find(db, recruiter_id)

    if record is None:
        abort(404, "Recruiter not found")

    company_id = record["CompanyId"]

    if not company_profile.is_verified(db, company_id):
        return None

    return company_id


@router.get("/listings")
def my_listings():

    recruiter_id = require_role(request, "Recruiter")

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None:
            abort(404, "Recruiter not found")

        listings = []

        if record["CompanyId"] is not None:
            listings = internship_listing.for_company(
                db,
                record["CompanyId"]
            )

        verified = company_profile.is_verified(
            db,
            record["CompanyId"]
        )

    return page(
        request,
        "recruiter_listings.html",
        listings=listings,
        verified=verified
    )


@router.get("/listings/new")
def new_listing_page():

    recruiter_id = require_role(request, "Recruiter")

    with connect(current_app.config["DB_PATH"]) as db:
        company_id = verified_company_id(db, recruiter_id)

    if company_id is None:
        flash(request, "Your company must be verified before posting")
        return redirect("/recruiter/company")

    return page(
        request,
        "listing_form.html",
        listing=None,
        job_types=internship_listing.JOB_TYPES
    )


@router.post("/listings/new")
def create_listing():

    recruiter_id = require_role(request, "Recruiter")

    title = request.form.get("title", "")
    description = request.form.get("description", "")
    location = request.form.get("location", "")
    eligibility = request.form.get("eligibility", "")
    skills = request.form.get("skills", "")
    job_type = request.form.get("job_type", "")
    start_date = request.form.get("start_date", "")
    end_date = request.form.get("end_date", "")
    deadline = request.form.get("deadline", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:

        company_id = verified_company_id(db, recruiter_id)

        if company_id is None:
            flash(request, "Your company must be verified before posting")
            return redirect("/recruiter/company")

        try:
            internship_listing.create(
                db,
                company_id,
                title.strip(),
                description.strip(),
                location.strip(),
                eligibility.strip(),
                skills.strip(),
                job_type,
                start_date,
                end_date,
                deadline
            )

        except ValueError as error:
            return page(
                request,
                "listing_form.html",
                error=str(error),
                listing={
                    "Title": title,
                    "Description": description,
                    "Location": location,
                    "Eligibility": eligibility,
                    "Skills": skills,
                    "JobType": job_type,
                    "StartDate": start_date,
                    "EndDate": end_date,
                    "Deadline": deadline
                },
                job_types=internship_listing.JOB_TYPES
            )

    flash(request, "Internship listing created successfully")

    return redirect("/recruiter/listings")


@router.get("/listings/<int:listing_id>/edit")
def edit_listing_page(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    with connect(current_app.config["DB_PATH"]) as db:

        company_id = verified_company_id(db, recruiter_id)

        if company_id is None:
            flash(request, "Your company must be verified first")
            return redirect("/recruiter/company")

        listing = internship_listing.find_for_company(
            db, company_id, listing_id
        )

    if listing is None:
        abort(404, "Listing not found")

    if listing["Status"] != "Open":
        flash(request, "Closed listings cannot be edited")
        return redirect("/recruiter/listings")

    return page(
        request,
        "listing_form.html",
        listing=listing,
        editing=True,
        job_types=internship_listing.JOB_TYPES
    )


@router.post("/listings/<int:listing_id>/edit")
def edit_listing(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    title = request.form.get("title", "")
    description = request.form.get("description", "")
    location = request.form.get("location", "")
    eligibility = request.form.get("eligibility", "")
    skills = request.form.get("skills", "")
    job_type = request.form.get("job_type", "")
    start_date = request.form.get("start_date", "")
    end_date = request.form.get("end_date", "")
    deadline = request.form.get("deadline", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:

        company_id = verified_company_id(db, recruiter_id)

        if company_id is None:
            flash(request, "Your company must be verified first")
            return redirect("/recruiter/company")

        try:
            internship_listing.update(
                db,
                company_id,
                listing_id,
                title.strip(),
                description.strip(),
                location.strip(),
                eligibility.strip(),
                skills.strip(),
                job_type,
                start_date,
                end_date,
                deadline
            )

        except ValueError as error:
            return page(
                request,
                "listing_form.html",
                error=str(error),
                editing=True,
                listing={
                    "ListingId": listing_id,
                    "Title": title,
                    "Description": description,
                    "Location": location,
                    "Eligibility": eligibility,
                    "Skills": skills,
                    "JobType": job_type,
                    "StartDate": start_date,
                    "EndDate": end_date,
                    "Deadline": deadline
                },
                job_types=internship_listing.JOB_TYPES
            )

    flash(request, "Internship listing updated successfully")

    return redirect("/recruiter/listings")


@router.post("/listings/<int:listing_id>/close")
def close_listing(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None or record["CompanyId"] is None:
            abort(404, "Recruiter not found")

        try:
            internship_listing.close(
                db,
                record["CompanyId"],
                listing_id
            )

        except ValueError as error:
            flash(request, str(error))
            return redirect("/recruiter/listings")

    flash(request, "Internship listing closed")

    return redirect("/recruiter/listings")