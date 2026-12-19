def find(db, admin_id):
    return db.execute(
        "SELECT * FROM Administrators WHERE AdminId = ?",
        (admin_id,)
    ).fetchone()


def get_companies(db):
    return db.execute(
        "SELECT * FROM CompanyProfiles ORDER BY CompanyId"
    ).fetchall()


def verify_company(db, company_id, status):

    if status not in ("Verified", "Rejected"):
        raise ValueError("Invalid verification status")

    cursor = db.execute(
        """
        UPDATE CompanyProfiles
        SET VerificationStatus = ?
        WHERE CompanyId = ?
        """,
        (status, company_id)
    )

    if cursor.rowcount == 0:
        raise ValueError("Company not found")
    def get_listings(db):
       return db.execute(
        """
        SELECT i.*, c.Name AS CompanyName
        FROM InternshipListings i
        JOIN CompanyProfiles c
        ON i.CompanyId = c.CompanyId
        ORDER BY i.ListingId
        """
    ).fetchall()


def close_listing(db, listing_id):
    cursor = db.execute(
        """
        UPDATE InternshipListings
        SET Status = 'Closed'
        WHERE ListingId = ?
        """,
        (listing_id,)
    )

    if cursor.rowcount == 0:
        raise ValueError("Listing not found")