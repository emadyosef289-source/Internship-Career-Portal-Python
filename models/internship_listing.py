from datetime import date
def get_all(db, keyword="", skills="", job_type=""):

    return db.execute(
        """
        SELECT i.*, c.Name AS CompanyName
        FROM InternshipListings i
        JOIN CompanyProfiles c
        ON i.CompanyId = c.CompanyId

        WHERE i.Status = 'Open'
        AND c.VerificationStatus = 'Verified'
        AND date(i.Deadline) >= date('now', 'localtime')

        AND (i.Title LIKE ? OR i.Description LIKE ?)
        AND i.Skills LIKE ?
        AND (? = '' OR i.JobType = ?)

        ORDER BY i.Deadline
        """,
        (
            "%" + keyword + "%",
            "%" + keyword + "%",
            "%" + skills + "%",
            job_type,
            job_type
        )
    ).fetchall()


def find(db, listing_id):

    return db.execute(
        """
        SELECT i.*, c.Name AS CompanyName
        FROM InternshipListings i
        JOIN CompanyProfiles c
        ON i.CompanyId = c.CompanyId

        WHERE i.ListingId = ?
        AND i.Status = 'Open'
        AND c.VerificationStatus = 'Verified'
        AND date(i.Deadline) >= date('now', 'localtime')
        """,
        (listing_id,)
    ).fetchone()
JOB_TYPES = ("Full-time", "Part-time")


def for_company(db, company_id):

    return db.execute(
        """
        SELECT *
        FROM InternshipListings
        WHERE CompanyId = ?
        ORDER BY ListingId DESC
        """,
        (company_id,)
    ).fetchall()

def _validate(title, description, location, eligibility, skills,
              job_type, start_date, end_date, deadline,
              allow_past_deadline=False):

    fields = (title, description, location, eligibility,
              skills, job_type, start_date, end_date, deadline)

    if not all(fields):
        raise ValueError("Please complete all fields")

    if job_type not in JOB_TYPES:
        raise ValueError("Invalid job type")

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
        last_day = date.fromisoformat(deadline)
    except ValueError:
        raise ValueError("Invalid date format")

    if last_day < date.today() and not allow_past_deadline:
        raise ValueError("Deadline cannot be in the past")

    if end < start:
        raise ValueError("End date must be after start date")

    if last_day > start:
        raise ValueError("Deadline must be before the start date")


def create(db, company_id, title, description, location,
           eligibility, skills, job_type,
           start_date, end_date, deadline):

    _validate(title, description, location, eligibility, skills,
              job_type, start_date, end_date, deadline)

    cursor = db.execute(
        """
        INSERT INTO InternshipListings
        (CompanyId, Title, Description, Location, Eligibility,
         Skills, JobType, StartDate, EndDate, Deadline)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (company_id, title, description, location, eligibility,
         skills, job_type, start_date, end_date, deadline)
    )

    return cursor.lastrowid


def find_for_company(db, company_id, listing_id):
    """Return the listing only if it belongs to this company."""

    return db.execute(
        """
        SELECT *
        FROM InternshipListings
        WHERE ListingId = ?
        AND CompanyId = ?
        """,
        (listing_id, company_id)
    ).fetchone()


def update(db, company_id, listing_id, title, description, location,
           eligibility, skills, job_type,
           start_date, end_date, deadline):

    current = find_for_company(db, company_id, listing_id)

    if current is None:
        raise ValueError("Listing not found")

    if current["Status"] != "Open":
        raise ValueError("Closed listings cannot be edited")

    # keep an old deadline as it is, but do not accept a new past one
    unchanged_deadline = deadline == current["Deadline"]

    _validate(title, description, location, eligibility, skills,
              job_type, start_date, end_date, deadline,
              allow_past_deadline=unchanged_deadline)

    db.execute(
        """
        UPDATE InternshipListings
        SET Title = ?, Description = ?, Location = ?,
            Eligibility = ?, Skills = ?, JobType = ?,
            StartDate = ?, EndDate = ?, Deadline = ?
        WHERE ListingId = ?
        AND CompanyId = ?
        """,
        (title, description, location, eligibility, skills,
         job_type, start_date, end_date, deadline,
         listing_id, company_id)
    )


def close(db, company_id, listing_id):

    cursor = db.execute(
        """
        UPDATE InternshipListings
        SET Status = 'Closed'
        WHERE ListingId = ?
        AND CompanyId = ?
        AND Status = 'Open'
        """,
        (listing_id, company_id)
    )

    if cursor.rowcount == 0:
        raise ValueError("Listing not found or already closed")