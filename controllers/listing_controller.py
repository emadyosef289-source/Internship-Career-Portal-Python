from flask import Blueprint, request, current_app, abort

from database import connect
from helpers import page, require_role
from models import internship_listing


router = Blueprint("listings", __name__, url_prefix="/internships")


@router.get("")
def index():
    keyword = request.args.get("keyword", "")
    skills = request.args.get("skills", "")
    job_type = request.args.get("job_type", "")

    require_role(request, "Student")

    with connect(	"current_app.config[""DB_PATH""]") as db:

        listings = internship_listing.get_all(
            db,
            keyword,
            skills,
            job_type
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

    with connect(	"current_app.config[""DB_PATH""]") as db:

        listing = internship_listing.find(
            db,
            listing_id
        )

    if listing is None:
        abort(
            404,
            "Internship not found"
        )

    return page(
        request,
        "listing_details.html",
        listing=listing
    )