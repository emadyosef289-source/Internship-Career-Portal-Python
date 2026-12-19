# Internship & Career Portal

## Team Members

- Youssef Emad - 202508697
- Reem Sayed - 202510560

## Project Overview

CSAI 203 - Phase 5

A web application that connects students with recruiters and helps students find internships, submit applications, track application status and receive interview invitations.

The system follows the MVC architecture and uses Flask with an SQLite database.

## Technologies

- Python 3.13
- Flask
- SQLite
- HTML and CSS
- Jinja2
- Docker
- GitHub Actions
- unittest

## System Features

### Student

- Account registration and login
- Password recovery
- Profile management
- CV upload and replacement
- Browse and search internships
- Submit and withdraw applications
- Track application status
- View interview invitations
- Receive notifications

### Recruiter

- Company profile management
- Create, edit and close internship listings
- Review applicants
- Download applicant CVs
- Update application status
- Schedule interviews
- Receive application notifications

### Administrator

- Review company profiles
- Approve or reject companies
- Review internship listings
- Close internship listings

## Windows Setup

Open the project folder in VS Code and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe setup_demo.py
.\.venv\Scripts\python.exe app.py
```

Open `http://127.0.0.1:8000` in your browser.

## Administrator Setup

Run the following command to create an administrator account:

```powershell
.\.venv\Scripts\python.exe create_admin.py
```

Enter the administrator email and password, then log in using the created account.

## Password Recovery Setup

Configure the email environment variables before starting the application:

```powershell
$env:MAIL_EMAIL = Read-Host "Enter email"
$env:MAIL_PASSWORD = (Read-Host "Enter App Password" -MaskInput) -replace '\s',''
```

Never commit email credentials to GitHub.

## Unit Tests

Run the automated tests from the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Test Results

| Category | Passed Tests |
|---|---:|
| Password Recovery | 4 |
| Notifications | 6 |
| Interviews | 2 |
| Security | 4 |
| Performance | 1 |
| Total | 17 |

The automated tests cover selected system functions. Full manual integration testing and non-functional requirement verification are pending.

## Docker

Build the Docker image:

```bash
docker build -t internship-portal .
```

Run the container:

```bash
docker run --rm -p 8000:8000 internship-portal
```

Open `http://localhost:8000` in your browser.

Docker must be installed to run these commands locally. Demo data and email configuration require additional setup.

## GitHub Actions

The CI workflow automatically runs on every push and pull request.

It performs:

- Dependency installation
- Automated unit testing
- Docker image build
- Docker container smoke test

Previous CI runs successfully completed the Docker build and homepage smoke test. The latest integration workflow requires final verification.

## Phase 5 Work Distribution

### Youssef Emad

- FR03: Password Recovery
- FR12: Interview Invitations
- FR19: Notifications
- Docker configuration
- GitHub Actions
- Unit testing
- System integration

### Reem Sayed - Assigned Tasks

- FR13: Company Profile and Verification
- FR14: Create Internship Listings
- FR15: Edit and Close Listings
- FR16: Review Applicants
- FR17: Update Application Status
- FR18: Schedule Interviews
- FR20: Admin Verification and Moderation

## Security and Privacy

The application includes:

- Password hashing
- Role-based access control
- CSRF protection
- Parameterized SQL queries
- Password reset token expiration
- CV access restrictions

Local databases, uploaded CVs, session keys, email credentials and virtual environments must not be committed to GitHub.

## Project Status

The student, recruiter and administrator features have been integrated into the Flask application.

The project has passed 17 automated tests. Final manual integration testing, non-functional requirement verification and documentation are pending.

## Delivery

The final submission will be prepared from the merged main branch after final verification.