from flask import Blueprint, request, abort
from helpers import page, require_role
from repositories import listing_repository


router = Blueprint(
    "listings", __name__, url_prefix="/internships"
)


@router.get("")
def index():
    keyword = request.args.get("keyword", "")
    skills = request.args.get("skills", "")
    job_type = request.args.get("job_type", "")

    require_role(request, "Student")

    listings = listing_repository.get_all(
        keyword, skills, job_type
    )

    return page(
        request,
        "listings.html",
        listings=listings,
        keyword=keyword,
        skills=skills,
        job_type=job_type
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