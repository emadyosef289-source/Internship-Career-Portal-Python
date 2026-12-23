CREATE TABLE IF NOT EXISTS Users (
    UserId INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Email TEXT NOT NULL UNIQUE,
    PasswordHash TEXT NOT NULL,
    Role TEXT NOT NULL,
    AccountStatus TEXT DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS Students (
    StudentId INTEGER PRIMARY KEY REFERENCES Users(UserId),
    Major TEXT DEFAULT '',
    Skills TEXT DEFAULT '',
    GraduationYear INTEGER DEFAULT 0,
    Summary TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS CompanyProfiles (
    CompanyId INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Description TEXT NOT NULL,
    Website TEXT NOT NULL,
    Contact TEXT NOT NULL,
    VerificationStatus TEXT DEFAULT 'Pending'
);

CREATE TABLE IF NOT EXISTS Recruiters (
    RecruiterId INTEGER PRIMARY KEY REFERENCES Users(UserId),
    CompanyId INTEGER REFERENCES CompanyProfiles(CompanyId)
);

CREATE TABLE IF NOT EXISTS Administrators (
    AdminId INTEGER PRIMARY KEY REFERENCES Users(UserId)
);

CREATE TABLE IF NOT EXISTS CVs (
    CVId INTEGER PRIMARY KEY,
    StudentId INTEGER NOT NULL REFERENCES Students(StudentId),
    FileName TEXT NOT NULL,
    FilePath TEXT NOT NULL UNIQUE,
    UploadedAt TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS InternshipListings (
    ListingId INTEGER PRIMARY KEY,
    CompanyId INTEGER NOT NULL,
    Title TEXT NOT NULL,
    Description TEXT NOT NULL,
    Location TEXT NOT NULL,
    Eligibility TEXT NOT NULL,
    Skills TEXT NOT NULL,
    JobType TEXT NOT NULL,
    StartDate TEXT NOT NULL,
    EndDate TEXT NOT NULL,
    Deadline TEXT NOT NULL,
    Status TEXT NOT NULL DEFAULT 'Open',

    FOREIGN KEY (CompanyId)
        REFERENCES CompanyProfiles(CompanyId)
);

CREATE TABLE IF NOT EXISTS Applications (
    ApplicationId INTEGER PRIMARY KEY,
    StudentId INTEGER NOT NULL,
    ListingId INTEGER NOT NULL,
    CVId INTEGER NOT NULL,
    AppliedAt TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Status TEXT NOT NULL DEFAULT 'Applied',
    CoverNote TEXT NOT NULL DEFAULT '',

    FOREIGN KEY (StudentId)
        REFERENCES Students(StudentId),

    FOREIGN KEY (ListingId)
        REFERENCES InternshipListings(ListingId),

    FOREIGN KEY (CVId)
        REFERENCES CVs(CVId) ON DELETE RESTRICT,

    UNIQUE (StudentId, ListingId)
);
CREATE TABLE IF NOT EXISTS PasswordResetTokens (
    TokenId INTEGER PRIMARY KEY,
    UserId INTEGER NOT NULL,
    TokenHash TEXT NOT NULL UNIQUE,
    ExpiresAt TEXT NOT NULL,
    Used INTEGER NOT NULL DEFAULT 0,

    FOREIGN KEY (UserId)
        REFERENCES Users(UserId)
);

CREATE TABLE IF NOT EXISTS Interviews (
    InterviewId INTEGER PRIMARY KEY,
    ApplicationId INTEGER NOT NULL,
    InterviewDate TEXT NOT NULL,
    InterviewTime TEXT NOT NULL,
    InterviewMode TEXT NOT NULL DEFAULT 'In Person'
        CHECK (InterviewMode IN ('Online', 'In Person')),
    Location TEXT NOT NULL,
    Notes TEXT,
    Status TEXT NOT NULL DEFAULT 'Scheduled',
    FOREIGN KEY (ApplicationId)
        REFERENCES Applications(ApplicationId)
);

CREATE TABLE IF NOT EXISTS Notifications (
    NotificationId INTEGER PRIMARY KEY,
    UserId INTEGER NOT NULL,
    Message TEXT NOT NULL,
    CreatedAt TEXT DEFAULT CURRENT_TIMESTAMP,
    IsRead INTEGER NOT NULL DEFAULT 0,

    FOREIGN KEY (UserId)
        REFERENCES Users(UserId)
);
CREATE TABLE IF NOT EXISTS ApplicationStatusHistory (
    HistoryId INTEGER PRIMARY KEY,
    ApplicationId INTEGER NOT NULL,
    RecruiterId INTEGER NOT NULL,
    OldStatus TEXT NOT NULL,
    NewStatus TEXT NOT NULL,
    ChangedAt TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (ApplicationId)
        REFERENCES Applications(ApplicationId),

    FOREIGN KEY (RecruiterId)
        REFERENCES Recruiters(RecruiterId)
);
CREATE TABLE IF NOT EXISTS SavedInternships (
    StudentId INTEGER NOT NULL,
    ListingId INTEGER NOT NULL,
    PRIMARY KEY (StudentId, ListingId),
    FOREIGN KEY (StudentId) REFERENCES Students(StudentId),
    FOREIGN KEY (ListingId) REFERENCES InternshipListings(ListingId)
);