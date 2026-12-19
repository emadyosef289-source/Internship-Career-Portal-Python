def find(db, company_id):
    return db.execute(
        "SELECT * FROM CompanyProfiles WHERE CompanyId = ?",
        (company_id,)
    ).fetchone()


def save(db, recruiter, name, description, website, contact):

    if not all((name, description, website, contact)):
        raise ValueError("Please complete all fields")

    company_id = recruiter["CompanyId"]

    if company_id is None:

        cursor = db.execute(
            """
            INSERT INTO CompanyProfiles
            (Name, Description, Website, Contact)
            VALUES (?, ?, ?, ?)
            """,
            (name, description, website, contact)
        )

        db.execute(
            """
            UPDATE Recruiters
            SET CompanyId = ?
            WHERE RecruiterId = ?
            """,
            (cursor.lastrowid, recruiter["RecruiterId"])
        )

    else:

        db.execute(
            """
            UPDATE CompanyProfiles
            SET Name = ?,
                Description = ?,
                Website = ?,
                Contact = ?,
                VerificationStatus = 'Pending'
            WHERE CompanyId = ?
            """,
            (name, description, website, contact, company_id)
        )
        def is_verified(db, company_id):
          if company_id is None:
            return False

    row = db.execute(
        """
        SELECT VerificationStatus
        FROM CompanyProfiles
        WHERE CompanyId = ?
        """,
        (company_id,)
    ).fetchone()

    return row is not None and row["VerificationStatus"] == "Verified"