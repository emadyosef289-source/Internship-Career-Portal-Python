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