from fastapi import APIRouter, Request, HTTPException

from database import connect
from helpers import page, require_role
from models import internship_listing


router = APIRouter(prefix="/internships")


@router.get("")
def index(
    request: Request,
    keyword: str = "",
    skills: str = "",
    job_type: str = ""
):

    require_role(request, "Student")

    with connect(request.app.state.db_path) as db:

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


@router.get("/{listing_id}")
def details(request: Request, listing_id: int):

    require_role(request, "Student")

    with connect(request.app.state.db_path) as db:

        listing = internship_listing.find(
            db,
            listing_id
        )

    if listing is None:
        raise HTTPException(
            404,
            "Internship not found"
        )

    return page(
        request,
        "listing_details.html",
        listing=listing
    )