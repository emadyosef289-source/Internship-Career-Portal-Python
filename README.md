# Internship & Career Portal

## Team Members

- Youssef Emad - 202508697
- Reem Sayed - 202510560

## Project Overview

CSAI 203 - Phase 5 (In Progress)

A web application that connects students with recruiters
and helps students find internships and track applications.

## Technologies

- Python 3.13
- Flask
- SQLite
- HTML and CSS
- Jinja2
- Docker
- GitHub Actions
- unittest

## Windows Setup

Open the project folder in VS Code and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe setup_demo.py
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:8000

## Password Recovery Setup

Configure the email environment variables before starting
the application:

```powershell
$env:MAIL_EMAIL = Read-Host "Enter email"
$env:MAIL_PASSWORD = (Read-Host "Enter App Password" -MaskInput) -replace '\s',''
```

Never commit email credentials to GitHub.

## Unit Tests

Run the automated tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

Current verified results:

- Password Recovery: 4 tests passed
- Notifications: 6 tests passed
- Interviews: 2 tests passed
- Total: 12 tests passed

## Docker

Build the Docker image:

```bash
docker build -t internship-portal .
```

Run the container:

```bash
docker run --rm -p 8000:8000 internship-portal
```

Open http://localhost:8000

Docker must be installed to run these commands locally.
Demo data and email configuration require additional setup.

## GitHub Actions

The CI workflow automatically runs on every push
and pull request.

It performs:

- Dependency installation
- Unit testing
- Docker image build
- Docker container smoke test

The latest verified workflow completed successfully.

## Phase 5 Work Distribution

### Youssef Emad

- FR03: Password Recovery
- FR12: Interview Invitations
- FR19: Notifications
- Docker configuration
- GitHub Actions
- Unit testing

### Reem Sayed (Assigned Tasks)

- FR13: Company Profile and Verification
- FR14: Create Internship Listings
- FR15: Edit and Close Listings
- FR16: Review Applicants
- FR17: Update Application Status
- FR18: Schedule Interviews
- FR20: Admin Verification and Moderation

## Current Project Status

Password recovery has been implemented and manually tested.

Student interview and notification pages have been
implemented. Integration with recruiter actions is pending.

All 12 current unit tests, the Docker build and the
Docker homepage smoke test have passed.

Full integration testing and final documentation
are pending.

## Security and Privacy

Do not commit local databases, uploaded CVs,
session keys, email credentials or virtual environments.

## Delivery

The final submission will be prepared from the merged
main branch after integration and testing.