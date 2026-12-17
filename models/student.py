from datetime import date


def find(db, student_id):
    return db.execute(
        "SELECT * FROM Students WHERE StudentId = ?",
        (student_id,)
    ).fetchone()


def update(db, student_id, major, skills,
           graduation_year, summary):

    if not 1900 <= graduation_year <= date.today().year + 10:
        raise ValueError("Invalid graduation year")

    db.execute(
        """
        UPDATE Students
        SET Major = ?,
            Skills = ?,
            GraduationYear = ?,
            Summary = ?
        WHERE StudentId = ?
        """,
        (major, skills, graduation_year,
         summary, student_id)
    )