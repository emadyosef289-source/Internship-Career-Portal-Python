from flask import Blueprint, request, current_app, abort

from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash
from models import admin

router = Blueprint("admin", __name__, url_prefix="/admin")


@router.get("/companies")
def companies():

    admin_id = require_role(request, "Admin")

    with connect(current_app.config["DB_PATH"]) as db:

        if admin.find(db, admin_id) is None:
            abort(403)

        records = admin.get_companies(db)

    return page(request, "admin_companies.html", companies=records)


@router.post("/companies/<int:company_id>/verify")
def verify_company(company_id):

    admin_id = require_role(request, "Admin")

    status = request.form.get("status", "")
    csrf = request.form.get("csrf", "")

    check_csrf(request, csrf)

    with connect(current_app.config["DB_PATH"]) as db:

        if admin.find(db, admin_id) is None:
            abort(403)

        try:
            admin.verify_company(db, company_id, status)

        except ValueError as error:
            flash(request, str(error))
            return redirect("/admin/companies")

    flash(request, "Company status updated")

    return redirect("/admin/companies")
@router.get("/listings")
def listings():

    admin_id = require_role(request, "Admin")

    with connect(current_app.config["DB_PATH"]) as db:

        if admin.find(db, admin_id) is None:
            abort(403)

        records = admin.get_listings(db)

    return page(request, "admin_listings.html", listings=records)


@router.post("/listings/<int:listing_id>/close")
def close_listing(listing_id):

    admin_id = require_role(request, "Admin")

    check_csrf(request, request.form.get("csrf", ""))

    with connect(current_app.config["DB_PATH"]) as db:

        if admin.find(db, admin_id) is None:
            abort(403)

        try:
            admin.close_listing(db, listing_id)

        except ValueError as error:
            flash(request, str(error))
            return redirect("/admin/listings")

    flash(request, "Listing closed successfully")

    return redirect("/admin/listings")