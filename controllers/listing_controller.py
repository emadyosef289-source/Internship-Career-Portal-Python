from flask import Blueprint, request, abort
from helpers import page, require_role, check_csrf, redirect, flash
from repositories import listing_repository
from listing_strategy import get_strategy


router = Blueprint(
    "listings", __name__, url_prefix="/internships"
)


@router.get("")
def index():

    keyword = request.args.get("keyword", "")
    skills = request.args.get("skills", "")
    job_type = request.args.get("job_type", "")
    sort_by = request.args.get("sort_by", "")

    require_role(request, "Student")

    listings = listing_repository.get_all(
        keyword, skills, job_type
    )

    strategy = get_strategy(sort_by)
    listings = strategy.sort(listings)

    return page(
        request,
        "listings.html",
        listings=listings,
        keyword=keyword,
        skills=skills,
        job_type=job_type,
        sort_by=sort_by
    )


@router.get("/<int:listing_id>")
def details(listing_id):

    require_role(request, "Student")

    listing = listing_repository.find(listing_id)

    if listing is None:
        abort(404, "Internship not found")

    return page(
        request,
        "listing_details.html",
        listing=listing
    )


@router.post("/<int:listing_id>/save")
def save(listing_id):

    student_id = require_role(request, "Student")
    check_csrf(request, request.form.get("csrf"))

    if listing_repository.find(listing_id) is None:
        abort(404, "Internship not found")

    listing_repository.save_listing(student_id, listing_id)

    flash(request, "Internship saved successfully")

    return redirect("/internships/saved")


@router.get("/saved")
def saved():

    student_id = require_role(request, "Student")

    listings = listing_repository.get_saved_listings(student_id)

    return page(
        request,
        "saved_listings.html",
        listings=listings
    )


@router.post("/<int:listing_id>/remove")
def remove(listing_id):

    student_id = require_role(request, "Student")
    check_csrf(request, request.form.get("csrf"))

    listing_repository.remove_saved_listing(
        student_id, listing_id
    )

    flash(request, "Internship removed successfully")

    return redirect("/internships/saved")