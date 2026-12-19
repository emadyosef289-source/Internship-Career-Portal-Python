from flask import current_app
from database import connect
from models import recruiter, company_profile, internship_listing


JOB_TYPES = internship_listing.JOB_TYPES


def get_all(keyword="", skills="", job_type=""):
    with connect(current_app.config["DB_PATH"]) as db:
        return internship_listing.get_all(
            db, keyword, skills, job_type
        )


def find(listing_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return internship_listing.find(db, listing_id)


def verified_company_id(db, recruiter_id):
    record = recruiter.find(db, recruiter_id)

    if record is None:
        raise LookupError("Recruiter not found")

    company_id = record["CompanyId"]

    if not company_profile.is_verified(db, company_id):
        return None

    return company_id


def get_verified_company(recruiter_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return verified_company_id(db, recruiter_id)


def my_listings(recruiter_id):
    with connect(current_app.config["DB_PATH"]) as db:

        record = recruiter.find(db, recruiter_id)

        if record is None:
            raise LookupError("Recruiter not found")

        company_id = record["CompanyId"]
        listings = []

        if company_id is not None:
            listings = internship_listing.for_company(
                db, company_id
            )

        verified = company_profile.is_verified(
            db, company_id
        )

        return listings, verified


def create(recruiter_id, title, description, location,
           eligibility, skills, job_type,
           start_date, end_date, deadline):

    with connect(current_app.config["DB_PATH"]) as db:

        db.execute("BEGIN IMMEDIATE")

        company_id = verified_company_id(db, recruiter_id)

        if company_id is None:
            return False

        internship_listing.create(
            db, company_id, title, description,
            location, eligibility, skills, job_type,
            start_date, end_date, deadline
        )

        return True


def find_for_company(recruiter_id, listing_id):
    with connect(current_app.config["DB_PATH"]) as db:

        company_id = verified_company_id(db, recruiter_id)

        if company_id is None:
            return False, None

        listing = internship_listing.find_for_company(
            db, company_id, listing_id
        )

        return True, listing


def update(recruiter_id, listing_id, title, description,
           location, eligibility, skills, job_type,
           start_date, end_date, deadline):

    with connect(current_app.config["DB_PATH"]) as db:

        db.execute("BEGIN IMMEDIATE")

        company_id = verified_company_id(db, recruiter_id)

        if company_id is None:
            return False

        internship_listing.update(
            db, company_id, listing_id, title,
            description, location, eligibility,
            skills, job_type, start_date,
            end_date, deadline
        )

        return True


def close(recruiter_id, listing_id):
    with connect(current_app.config["DB_PATH"]) as db:

        db.execute("BEGIN IMMEDIATE")

        record = recruiter.find(db, recruiter_id)

        if record is None or record["CompanyId"] is None:
            raise LookupError("Recruiter not found")

        internship_listing.close(
            db, record["CompanyId"], listing_id
        )
def save_listing(student_id, listing_id):
    with connect(current_app.config["DB_PATH"]) as db:
        db.execute(
            """INSERT OR IGNORE INTO SavedInternships
            (StudentId, ListingId) VALUES (?, ?)""",
            (student_id, listing_id)
        )


def get_saved_listings(student_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return db.execute(
            """SELECT l.* FROM InternshipListings l
            JOIN SavedInternships s
            ON l.ListingId = s.ListingId
            WHERE s.StudentId = ?""",
            (student_id,)
        ).fetchall()


def remove_saved_listing(student_id, listing_id):
    with connect(current_app.config["DB_PATH"]) as db:
        db.execute(
            """DELETE FROM SavedInternships
            WHERE StudentId = ? AND ListingId = ?""",
            (student_id, listing_id)
        )