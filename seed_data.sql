INSERT INTO CompanyProfiles
(Name, Description, Website, Contact, VerificationStatus)

SELECT
    'Tech Solutions',
    'Demo software company',
    'https://example.com',
    'hr@example.com',
    'Verified'

WHERE NOT EXISTS (
    SELECT 1 FROM CompanyProfiles
    WHERE Name = 'Tech Solutions'
    AND Contact = 'hr@example.com'
);


INSERT INTO InternshipListings
(
    CompanyId, Title, Description, Location,
    Eligibility, Skills, JobType,
    StartDate, EndDate, Deadline, Status
)

SELECT
    CompanyId,
    'Software Developer Intern',
    'Software development internship',
    'Cairo',
    'Engineering Students',
    'Python, SQL',
    'Full-time',
    date('now', '+30 days'),
    date('now', '+90 days'),
    date('now', '+20 days'),
    'Open'

FROM CompanyProfiles c

WHERE c.Name = 'Tech Solutions'
AND c.Contact = 'hr@example.com'

AND NOT EXISTS (
    SELECT 1 FROM InternshipListings i
    WHERE i.CompanyId = c.CompanyId
    AND i.Title = 'Software Developer Intern'
);


INSERT INTO InternshipListings
(
    CompanyId, Title, Description, Location,
    Eligibility, Skills, JobType,
    StartDate, EndDate, Deadline, Status
)

SELECT
    CompanyId,
    'Web Developer Intern',
    'Website development internship',
    'Giza',
    'University Students',
    'HTML, CSS',
    'Part-time',
    date('now', '+30 days'),
    date('now', '+90 days'),
    date('now', '+20 days'),
    'Open'

FROM CompanyProfiles c

WHERE c.Name = 'Tech Solutions'
AND c.Contact = 'hr@example.com'

AND NOT EXISTS (
    SELECT 1 FROM InternshipListings i
    WHERE i.CompanyId = c.CompanyId
    AND i.Title = 'Web Developer Intern'
);