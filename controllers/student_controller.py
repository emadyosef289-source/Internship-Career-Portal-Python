from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Request, Form
from fastapi import File, UploadFile, HTTPException
from fastapi.responses import FileResponse

from database import connect
from helpers import page, redirect
from helpers import require_role, check_csrf, flash

from models import student, cv


router = APIRouter(prefix="/student")

MAX_CV_SIZE = 5 * 1024 * 1024


@router.get("/profile")
def profile_page(request: Request):

    student_id = require_role(request, "Student")

    with connect(request.app.state.db_path) as db:
        record = student.find(db, student_id)

    if record is None:
        raise HTTPException(404, "Student not found")

    return page(
        request,
        "profile.html",
        student=record
    )


@router.post("/profile")
def update_profile(
    request: Request,
    major: str = Form(""),
    skills: str = Form(""),
    graduation_year: str = Form(""),
    summary: str = Form(""),
    csrf: str = Form("")
):

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    try:
        with connect(request.app.state.db_path) as db:

            if student.find(db, student_id) is None:
                raise HTTPException(404, "Student not found")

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
def cv_page(request: Request):

    student_id = require_role(request, "Student")

    with connect(request.app.state.db_path) as db:
        record = cv.latest(db, student_id)

    return page(request, "cv.html", cv=record)


@router.post("/cv/upload")
async def upload_cv(
    request: Request,
    file: UploadFile = File(...),
    csrf: str = Form("")
):

    student_id = require_role(request, "Student")

    check_csrf(request, csrf)

    try:
        content = await file.read(MAX_CV_SIZE + 1)
    finally:
        await file.close()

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

    path = request.app.state.uploads / file_name

    path.write_bytes(content)

    try:
        with connect(request.app.state.db_path) as db:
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


@router.get("/cv/{cv_id}/download")
def download_cv(request: Request, cv_id: int):

    student_id = require_role(request, "Student")

    with connect(request.app.state.db_path) as db:
        record = cv.find_owned(db, student_id, cv_id)

    if record is None:
        raise HTTPException(404, "CV not found")

    path = request.app.state.uploads / record["FilePath"]

    if not path.is_file():
        raise HTTPException(404, "File not found")

    return FileResponse(
        path,
        media_type="application/pdf",
        filename=record["FileName"]
    )