from models import internship_listing, cv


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