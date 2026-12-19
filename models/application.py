from models import internship_listing, cv
from models import notification

def get_all(db, student_id):

    return db.execute(
        """
        SELECT a.*, i.Title, c.Name AS CompanyName

        FROM Applications a

        JOIN InternshipListings i
        ON a.ListingId = i.ListingId

        JOIN CompanyProfiles c
        ON i.CompanyId = c.CompanyId

        WHERE a.StudentId = ?

        ORDER BY a.AppliedAt DESC
        """,
        (student_id,)
    ).fetchall()


def exists(db, student_id, listing_id):

    return db.execute(
        """
        SELECT ApplicationId
        FROM Applications
        WHERE StudentId = ?
        AND ListingId = ?
        """,
        (student_id, listing_id)
    ).fetchone() is not None


def apply(db, student_id, listing_id, cover_note=""):

    db.execute("BEGIN IMMEDIATE")

    listing = internship_listing.find(db, listing_id)

    if listing is None:
        raise ValueError("Internship is not available")

    if exists(db, student_id, listing_id):
        raise ValueError("You already applied")

    student_cv = cv.latest(db, student_id)

    if student_cv is None:
        raise ValueError("Please upload your CV first")

    db.execute(
        """
        INSERT INTO Applications
        (StudentId, ListingId, CVId, CoverNote)
        VALUES (?, ?, ?, ?)
        """,
        (
            student_id,
            listing_id,
            student_cv["CVId"],
            cover_note
        )
    )


def withdraw(db, student_id, application_id):

    cursor = db.execute(
        """
        UPDATE Applications
        SET Status = 'Withdrawn'
        WHERE ApplicationId = ?
        AND StudentId = ?
        AND Status = 'Applied'
        """,
        (application_id, student_id)
    )

    return cursor.rowcount == 1
STATUSES = ("Under Review", "Shortlisted", "Accepted", "Rejected")


def for_listing(db, company_id, listing_id):
    """Applicants of one listing, only if it belongs to this company."""

    return db.execute(
        """
        SELECT a.ApplicationId, a.AppliedAt, a.Status, a.CoverNote,
               u.Name AS StudentName, u.Email,
               s.Major, s.Skills, s.GraduationYear, s.Summary,
               c.FileName AS CVFileName

        FROM Applications a

        JOIN InternshipListings i
        ON a.ListingId = i.ListingId

        JOIN Students s
        ON a.StudentId = s.StudentId

        JOIN Users u
        ON s.StudentId = u.UserId

        JOIN CVs c
        ON a.CVId = c.CVId

WHERE a.ListingId = ?
AND i.CompanyId = ?
AND a.Status != 'Withdrawn'

        ORDER BY a.AppliedAt DESC, a.ApplicationId DESC
        """,
        (listing_id, company_id)
    ).fetchall()


def find_for_company(db, company_id, application_id):
    """One application, only if its listing belongs to this company."""

    return db.execute(
        """
        SELECT a.*, c.FileName AS CVFileName, c.FilePath AS CVFilePath

        FROM Applications a

        JOIN InternshipListings i
        ON a.ListingId = i.ListingId

        JOIN CVs c
        ON a.CVId = c.CVId
WHERE a.ApplicationId = ?
AND i.CompanyId = ?
AND a.Status != 'Withdrawn'
        """,
        (application_id, company_id)
    ).fetchone()


def set_status(db, company_id, application_id, new_status, recruiter_id):

    if new_status not in STATUSES:
        raise ValueError("Invalid status")

    db.execute("BEGIN IMMEDIATE")

    record = find_for_company(db, company_id, application_id)

    if record is None:
        raise ValueError("Application not found")

    if record["Status"] == "Withdrawn":
        raise ValueError("Withdrawn applications cannot be changed")

    if record["Status"] != new_status:

        db.execute("""
            UPDATE Applications
            SET Status = ?
            WHERE ApplicationId = ?
        """, (new_status, application_id))

        db.execute("""
            INSERT INTO ApplicationStatusHistory
            (ApplicationId, RecruiterId, OldStatus, NewStatus)
            VALUES (?, ?, ?, ?)
        """, (
            application_id,
            recruiter_id,
            record["Status"],
            new_status
        ))

        notification.create(
            db,
            record["StudentId"],
            f"Your application status changed to {new_status}"
        )

    return record["ListingId"]