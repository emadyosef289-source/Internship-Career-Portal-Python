from pathlib import Path
from uuid import uuid4
from flask import current_app
from database import connect
from models import student, cv, interview


def find(student_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return student.find(db, student_id)


def update(student_id, major, skills, graduation_year, summary):
    with connect(current_app.config["DB_PATH"]) as db:
        if student.find(db, student_id) is None:
            return False

        student.update(
            db,
            student_id,
            major,
            skills,
            graduation_year,
            summary
        )

        return True


def latest_cv(student_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return cv.latest(db, student_id)


def upload_cv(student_id, original_name, content):
    file_name = uuid4().hex + ".pdf"
    path = current_app.config["UPLOADS"] / file_name

    path.write_bytes(content)

    try:
        with connect(current_app.config["DB_PATH"]) as db:
            cv.add(db, student_id, original_name, file_name)

    except Exception:
        path.unlink(missing_ok=True)
        raise


def download_cv(student_id, cv_id):
    with connect(current_app.config["DB_PATH"]) as db:
        record = cv.find_owned(db, student_id, cv_id)

    if record is None:
        return None, None

    uploads = Path(current_app.config["UPLOADS"]).resolve()
    path = (uploads / record["FilePath"]).resolve()

    if not path.is_relative_to(uploads) or not path.is_file():
        return record, None

    return record, path


def get_interviews(student_id):
    with connect(current_app.config["DB_PATH"]) as db:
        return interview.get_student_interviews(db, student_id)