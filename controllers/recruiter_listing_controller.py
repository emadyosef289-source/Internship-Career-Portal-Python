from flask import Blueprint, request, abort
from helpers import page, redirect
from helpers import require_role, check_csrf, flash
from repositories import listing_repository


router = Blueprint(
    "recruiter_listings",
    __name__,
    url_prefix="/recruiter"
)


@router.get("/listings")
def my_listings():

    recruiter_id = require_role(request, "Recruiter")

    try:
        listings, verified = listing_repository.my_listings(
            recruiter_id
        )

    except LookupError:
        abort(404, "Recruiter not found")

    return page(
        request,
        "recruiter_listings.html",
        listings=listings,
        verified=verified
    )


@router.get("/listings/new")
def new_listing_page():

    recruiter_id = require_role(request, "Recruiter")

    try:
        company_id = listing_repository.get_verified_company(
            recruiter_id
        )

    except LookupError:
        abort(404, "Recruiter not found")

    if company_id is None:
        flash(request, "Your company must be verified before posting")
        return redirect("/recruiter/company")

    return page(
        request,
        "listing_form.html",
        listing=None,
        job_types=listing_repository.JOB_TYPES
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

    try:
        created = listing_repository.create(
            recruiter_id,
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

        if not created:
            flash(request, "Your company must be verified before posting")
            return redirect("/recruiter/company")

    except LookupError:
        abort(404, "Recruiter not found")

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
            job_types=listing_repository.JOB_TYPES
        )

    flash(request, "Internship listing created successfully")

    return redirect("/recruiter/listings")


@router.get("/listings/<int:listing_id>/edit")
def edit_listing_page(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    try:
        verified, listing = listing_repository.find_for_company(
            recruiter_id, listing_id
        )

    except LookupError:
        abort(404, "Recruiter not found")

    if not verified:
        flash(request, "Your company must be verified first")
        return redirect("/recruiter/company")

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
        job_types=listing_repository.JOB_TYPES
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

    try:
        updated = listing_repository.update(
            recruiter_id,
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

        if not updated:
            flash(request, "Your company must be verified first")
            return redirect("/recruiter/company")

    except LookupError:
        abort(404, "Recruiter not found")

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
            job_types=listing_repository.JOB_TYPES
        )

    flash(request, "Internship listing updated successfully")

    return redirect("/recruiter/listings")


@router.post("/listings/<int:listing_id>/close")
def close_listing(listing_id):

    recruiter_id = require_role(request, "Recruiter")

    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    try:
        listing_repository.close(
            recruiter_id, listing_id
        )

    except LookupError:
        abort(404, "Recruiter not found")

    except ValueError as error:
        flash(request, str(error))
        return redirect("/recruiter/listings")

    flash(request, "Internship listing closed")

    return redirect("/recruiter/listings")