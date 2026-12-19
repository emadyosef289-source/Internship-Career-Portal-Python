import sqlite3
from pathlib import Path
from flask import current_app
from database import connect
from models import application, notification
from models import recruiter, internship_listing, interview


STATUSES = application.STATUSES


def get_all(student_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return application.get_all(db, student_id)

def apply(student_id, listing_id, cover_note):

    try:
        with connect(current_app.config["DB_PATH"]) as db:

            application.apply(
                db, student_id, listing_id, cover_note
            )

            recruiters = db.execute("""
                SELECT r.RecruiterId, i.Title
                FROM Recruiters r
                JOIN InternshipListings i
                    ON r.CompanyId = i.CompanyId
                WHERE i.ListingId = ?
            """, (listing_id,)).fetchall()

            for item in recruiters:
                notification.create(
                    db,
                    item["RecruiterId"],
                    f"New application for {item['Title']}"
                )

    except sqlite3.IntegrityError:
        raise ValueError("Unable to submit application")


def withdraw(student_id, application_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return application.withdraw(
            db, student_id, application_id
        )


def get_company_id(db, recruiter_id):

    record = recruiter.find(db, recruiter_id)

    if record is None or record["CompanyId"] is None:
        raise LookupError("Recruiter not found")

    return record["CompanyId"]


def get_applicants(recruiter_id, listing_id):
    with connect(current_app.config["DB_PATH"]) as db:

        company_id = get_company_id(db, recruiter_id)

        listing = internship_listing.find_for_company(
            db, company_id, listing_id
        )

        if listing is None:
            return None, []

        applications = application.for_listing(
            db, company_id, listing_id
        )

        return listing, applications


def download_cv(recruiter_id, application_id):
    with connect(current_app.config["DB_PATH"]) as db:

        company_id = get_company_id(db, recruiter_id)

        applied = application.find_for_company(
            db, company_id, application_id
        )

    if applied is None:
        return None, None

    uploads = Path(current_app.config["UPLOADS"]).resolve()
    path = (uploads / applied["CVFilePath"]).resolve()

    if not path.is_relative_to(uploads) or not path.is_file():
        return applied, None

    return applied, path


def set_status(recruiter_id, application_id, status):
    with connect(current_app.config["DB_PATH"]) as db:

        company_id = get_company_id(db, recruiter_id)

        return application.set_status(
            db, company_id, application_id,
            status, recruiter_id
        )


def schedule(recruiter_id, application_id,
             date, time, mode, location, notes):

    with connect(current_app.config["DB_PATH"]) as db:

        db.execute("BEGIN IMMEDIATE")

        company_id = get_company_id(db, recruiter_id)

        interview.schedule(
            db, company_id, application_id,
            date, time, mode, location, notes
        )


def reschedule(recruiter_id, interview_id,
               date, time, mode, location, notes):

    with connect(current_app.config["DB_PATH"]) as db:

        db.execute("BEGIN IMMEDIATE")

        company_id = get_company_id(db, recruiter_id)

        interview.reschedule(
            db, company_id, interview_id,
            date, time, mode, location, notes
        )