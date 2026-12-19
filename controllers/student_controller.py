from models import interview
from pathlib import Path
from uuid import uuid4

from flask import Blueprint, request, current_app, abort, send_file

from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash

from models import student, cv


router = Blueprint("student", __name__, url_prefix="/student")

MAX_CV_SIZE = 5 * 1024 * 1024


@router.get("/profile")
def profile_page():

    student_id = require_role(request, "Student")

    with connect(current_app.config["DB_PATH"]) as db:
        record = student.find(db, student_id)
        
    if record is None:
        abort(404, "Student not found")

    return page(
        request,
        "profile.html",
        student=record
    )


@router.post("/profile")
def update_profile():
    major = request.form.get("major", "")
    skills = request.form.get("skills", "")
    graduation_year = request.form.get("graduation_year", "")
    summary = request.form.get("summary", "")
    csrf = request.form.get("csrf", "")

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    try:
        with connect(current_app.config["DB_PATH"]) as db:

            if student.find(db, student_id) is None:
                abort(404, "Student not found")

            student.update(
                db,
                student_id,
                major,
                skills,
                int(graduation_year),
                summary
            )

        flash(request, "Profile updated successfully")

    except ValueError:
        flash(request, "Invalid graduation year")

    return redirect("/student/profile")


@router.get("/cv")
def cv_page():

    student_id = require_role(request, "Student")

    with connect(current_app.config["DB_PATH"]) as db:
        record = cv.latest(db, student_id)

    return page(request, "cv.html", cv=record)


@router.post("/cv/upload")
def upload_cv():
    file = request.files.get("file")
    csrf = request.form.get("csrf", "")
    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    if file is None:
        flash(request, "Select a PDF file")
        return redirect("/student/cv")

    try:
        content = file.read(MAX_CV_SIZE + 1)
    finally:
        file.close()

    original_name = Path(
        (file.filename or "").replace("\\", "/")
    ).name

    if (
        not content
        or len(content) > MAX_CV_SIZE
        or Path(original_name).suffix.lower() != ".pdf"
        or not content.startswith(b"%PDF-")
    ):
        flash(request, "Select a PDF file up to 5 MB")
        return redirect("/student/cv")

    file_name = uuid4().hex + ".pdf"

    path = current_app.config["UPLOADS"] / file_name

    path.write_bytes(content)

    try:
        with connect(current_app.config["DB_PATH"]) as db:
            cv.add(
                db,
                student_id,
                original_name,
                file_name
            )

    except Exception:
        path.unlink(missing_ok=True)
        raise

    flash(request, "CV uploaded successfully")

    return redirect("/student/cv")


@router.get("/cv/<int:cv_id>/download")
def download_cv(cv_id):

    student_id = require_role(request, "Student")

    with connect(current_app.config["DB_PATH"]) as db:
        record = cv.find_owned(db, student_id, cv_id)

    if record is None:
        abort(404, "CV not found")

    path = current_app.config["UPLOADS"] / record["FilePath"]

    if not path.is_file():
        abort(404, "File not found")

    return send_file(
        path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=record["FileName"]
    )
@router.get("/interviews")
def interviews_page():
    student_id = require_role(request, "Student")

    with connect(current_app.config["DB_PATH"]) as db:
        interviews = interview.get_student_interviews(db, student_id)

    return page(request, "interviews.html", interviews=interviews)