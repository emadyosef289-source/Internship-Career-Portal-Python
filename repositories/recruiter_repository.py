from flask import current_app
from database import connect
from models import recruiter, company_profile


def find(recruiter_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return recruiter.find(db, recruiter_id)


def get_company(recruiter_id):
    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None:
            return False, None

        company = company_profile.find(
            db, record["CompanyId"]
        )

        return True, company


def save_company(recruiter_id, name, description, website, contact):
    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None:
            return False

        company_profile.save(
            db,
            record,
            name,
            description,
            website,
            contact
        )

        return True


def is_verified(company_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return company_profile.is_verified(db, company_id)