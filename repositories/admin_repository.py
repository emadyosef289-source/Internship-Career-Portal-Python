from flask import current_app
from database import connect
from models import admin


def check_admin(db, admin_id):

    if admin.find(db, admin_id) is None:
        raise PermissionError("Admin not found")


def get_companies(admin_id):
    with connect(current_app.config["DB_PATH"]) as db:

        check_admin(db, admin_id)

        return admin.get_companies(db)


def verify_company(admin_id, company_id, status):
    with connect(current_app.config["DB_PATH"]) as db:

        check_admin(db, admin_id)

        admin.verify_company(
            db, company_id, status
        )


def get_listings(admin_id):
    with connect(current_app.config["DB_PATH"]) as db:

        check_admin(db, admin_id)

        return admin.get_listings(db)


def close_listing(admin_id, listing_id):
    with connect(current_app.config["DB_PATH"]) as db:

        check_admin(db, admin_id)

        admin.close_listing(db, listing_id)