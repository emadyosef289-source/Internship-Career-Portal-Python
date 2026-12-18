# Internship & Career Portal — Python prototype
## Team Members

- Youssef Emad - 202508697
- Reem Sayed - 202510560

CSAI 203, Phase 4. Python / FastAPI / SQLite / Jinja2.

## Windows setup

Open the InternshipCareerPortal_Python_Finalfolder in Visual Studio or VS Code. Open PowerShell in that folder. Use Python 3.13 (the development environment).

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Initialize the database and load the fictional demonstration internships (run once on a fresh local database):

```powershell
.\.venv\Scripts\python.exe setup_demo.py
```

Start the website:

```powershell
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:8000. Stop the server with Ctrl+C. Create a fresh Student or Recruiter account using Register; no real accounts are included. In Visual Studio, select app.py as the startup item and .venv as the interpreter; in VS Code, use Run Python File in Terminal with the same interpreter.

## Manual verification checklist

- Register, reject a duplicate email, reject incorrect credentials, sign in and sign out.
- As a Student, save and reload your profile; upload, download and replace a demo PDF (maximum 5 MB).
- Browse the two demo listings; search, filter and view details.
- Check that applying without a CV is rejected; upload a demo CV, apply, check Applied status, reject a duplicate application, then withdraw and check Withdrawn status.
- As a Recruiter, save and reload a company profile; its verification status should be Pending. Student-only pages should reject recruiter access.

These are test procedures, not recorded pass results. Record actual results before submission. The seed dates are relative to the first insertion; old seed records may expire. Admin verification, recruiter listing management, recruiter-side status changes, interviews, password recovery and notifications are not implemented in this revision.

## Delivery

Keep source, HTML templates, CSS, schema.sql, seed_data.sql, requirements.txt and the revised report. Do not distribute .venv/, .vs/, __pycache__/ or data/ (local database, session key and CVs). Use the final merged Python source on main to produce the submission ZIP. Preserve personal branches and ensure commit history reflects actual contributions.
