from pathlib import Path
from flask import Blueprint, request, abort, send_file
from repositories import student_repository
from helpers import page, redirect
from helpers import require_role, check_csrf, flash


router = Blueprint("student", __name__, url_prefix="/student")

MAX_CV_SIZE = 5 * 1024 * 1024


@router.get("/profile")
def profile_page():

    student_id = require_role(request, "Student")

    record = student_repository.find(student_id)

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
        updated = student_repository.update(
            student_id,
            major,
            skills,
            int(graduation_year),
            summary
        )

        if not updated:
            abort(404, "Student not found")

        flash(request, "Profile updated successfully")

    except ValueError:
        flash(request, "Invalid graduation year")

    return redirect("/student/profile")


@router.get("/cv")
def cv_page():

    student_id = require_role(request, "Student")

    record = student_repository.latest_cv(student_id)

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

    student_repository.upload_cv(
        student_id,
        original_name,
        content
    )

    flash(request, "CV uploaded successfully")

    return redirect("/student/cv")


@router.get("/cv/<int:cv_id>/download")
def download_cv(cv_id):

    student_id = require_role(request, "Student")

    record, path = student_repository.download_cv(
        student_id,
        cv_id
    )

    if record is None:
        abort(404, "CV not found")

    if path is None:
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

    interviews = student_repository.get_interviews(student_id)

    return page(
        request,
        "interviews.html",
        interviews=interviews
    )