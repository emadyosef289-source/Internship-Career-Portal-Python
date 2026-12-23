from datetime import datetime
from models import application, notification


def get_student_interviews(db, student_id):
    return db.execute("""
        SELECT i.*, l.Title, c.Name AS CompanyName
        FROM Interviews i
        JOIN Applications a
            ON i.ApplicationId = a.ApplicationId
        JOIN InternshipListings l
            ON a.ListingId = l.ListingId
        JOIN CompanyProfiles c
            ON l.CompanyId = c.CompanyId
        WHERE a.StudentId = ?
        ORDER BY i.InterviewDate, i.InterviewTime
    """, (student_id,)).fetchall()


def schedule(db, company_id, application_id,
             date, time, mode, location, notes):

    record = application.find_for_company(
        db, company_id, application_id
    )

    if record is None:
        raise ValueError("Application not found")

    if record["Status"] in ("Withdrawn", "Rejected"):
        raise ValueError("Invalid application status")

    if mode not in ("Online", "In Person"):
        raise ValueError("Invalid interview mode")

    if not date or not time or not location.strip():
        raise ValueError("Please complete all fields")

    interview_date = datetime.fromisoformat(date + "T" + time)

    if interview_date <= datetime.now():
        raise ValueError("Interview must be in the future")

    db.execute("""
        INSERT INTO Interviews
        (ApplicationId, InterviewDate, InterviewTime,
         InterviewMode, Location, Notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (application_id, date, time,
          mode, location, notes))

    notification.create(
        db,
        record["StudentId"],
        f"Interview scheduled on {date} at {time}"
    )
def reschedule(db, company_id, interview_id,
               date, time, mode, location, notes):

    record = db.execute("""
        SELECT i.*, a.StudentId, a.Status AS ApplicationStatus
        FROM Interviews i
        JOIN Applications a
            ON i.ApplicationId = a.ApplicationId
        JOIN InternshipListings l
            ON a.ListingId = l.ListingId
        WHERE i.InterviewId = ?
        AND l.CompanyId = ?
    """, (interview_id, company_id)).fetchone()

    if record is None:
        raise ValueError("Interview not found")

    if record["ApplicationStatus"] in ("Withdrawn", "Rejected"):
        raise ValueError("Invalid application status")

    if mode not in ("Online", "In Person"):
        raise ValueError("Invalid interview mode")

    if not date or not time or not location.strip():
        raise ValueError("Please complete all fields")

    interview_date = datetime.fromisoformat(date + "T" + time)

    if interview_date <= datetime.now():
        raise ValueError("Interview must be in the future")

    db.execute("""
        UPDATE Interviews
        SET InterviewDate = ?,
            InterviewTime = ?,
            InterviewMode = ?,
            Location = ?,
            Notes = ?
        WHERE InterviewId = ?
    """, (date, time, mode, location, notes, interview_id))

    notification.create(
        db,
        record["StudentId"],
        f"Interview rescheduled to {date} at {time}"
    )