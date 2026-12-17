def latest(db, student_id):
    return db.execute(
        """
        SELECT * FROM CVs
        WHERE StudentId = ?
        ORDER BY UploadedAt DESC, CVId DESC
        LIMIT 1
        """,
        (student_id,)
    ).fetchone()


def find_owned(db, student_id, cv_id):
    return db.execute(
        """
        SELECT * FROM CVs
        WHERE StudentId = ? AND CVId = ?
        """,
        (student_id, cv_id)
    ).fetchone()


def add(db, student_id, file_name, file_path):
    db.execute(
        """
        INSERT INTO CVs
        (StudentId, FileName, FilePath)
        VALUES (?, ?, ?)
        """,
        (student_id, file_name, file_path)
    )