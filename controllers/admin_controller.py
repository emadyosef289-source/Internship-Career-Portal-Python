from flask import Blueprint, request, abort
from repositories import admin_repository
from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = Blueprint(
    "admin", __name__, url_prefix="/admin"
)


@router.get("/companies")
def companies():

    admin_id = require_role(request, "Admin")

    try:
        records = admin_repository.get_companies(
            admin_id
        )

    except PermissionError:
        abort(403)

    return page(
        request,
        "admin_companies.html",
        companies=records
    )


@router.post("/companies/<int:company_id>/verify")
def verify_company(company_id):

    admin_id = require_role(request, "Admin")

    status = request.form.get("status", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    try:
        admin_repository.verify_company(
            admin_id, company_id, status
        )

    except PermissionError:
        abort(403)

    except ValueError as error:
        flash(request, str(error))
        return redirect("/admin/companies")

    flash(request, "Company status updated")

    return redirect("/admin/companies")


@router.get("/listings")
def listings():

    admin_id = require_role(request, "Admin")

    try:
        records = admin_repository.get_listings(
            admin_id
        )

    except PermissionError:
        abort(403)

    return page(
        request,
        "admin_listings.html",
        listings=records
    )


@router.post("/listings/<int:listing_id>/close")
def close_listing(listing_id):

    admin_id = require_role(request, "Admin")

    check_csrf(request, request.form.get("csrf", ""))

    try:
        admin_repository.close_listing(
            admin_id, listing_id
        )

    except PermissionError:
        abort(403)

    except ValueError as error:
        flash(request, str(error))
        return redirect("/admin/listings")

    flash(request, "Listing closed successfully")

    return redirect("/admin/listings")