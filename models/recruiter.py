def find(db, recruiter_id):
    return db.execute(
        "SELECT * FROM Recruiters WHERE RecruiterId = ?",
        (recruiter_id,)
    ).fetchone()