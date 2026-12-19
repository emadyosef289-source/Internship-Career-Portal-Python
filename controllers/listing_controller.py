from flask import Blueprint, request, abort
from helpers import page, require_role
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