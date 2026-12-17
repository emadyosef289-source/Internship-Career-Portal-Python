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