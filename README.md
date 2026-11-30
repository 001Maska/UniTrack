# UniTrack — Installation & Setup Guide

Hi! I've uploaded our UniTrack project to GitHub. Follow these steps to set it up and run it on your computer.

**GitHub Repository:** https://github.com/001Maska/UniTrack

### 1. Install the required software

Make sure you have:

- Python 3.13
- Git
- VS Code (recommended)

### 2. Clone the project

Open Terminal (macOS/Linux) or PowerShell (Windows) and run:

```bash
git clone https://github.com/001Maska/UniTrack.git
cd UniTrack
```

Make sure you've accepted the GitHub collaborator invitation first, since the repository is private.

### 3. Create a virtual environment

On macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the beginning of your Terminal prompt.

### 4. Install the dependencies

```bash
python -m pip install -r requirements.txt
```

This installs Django and the other required Python packages.

### 5. Create your private environment file

In the main UniTrack folder, create a file named:

`.env`

Add:

```dotenv
DJANGO_SECRET_KEY=your-generated-secret-key
```

To generate a secret key, run:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated value into `.env`, replacing `your-generated-secret-key`.

Optionally, you can also set these (local development needs neither):

```dotenv
# Defaults to True. Set to False in production.
DJANGO_DEBUG=True
# Comma-separated list of host names, e.g. unitrack.example.com,www.unitrack.example.com
# Leave unset locally: with DEBUG on, Django allows 127.0.0.1 and localhost.
DJANGO_ALLOWED_HOSTS=
```

Do not upload `.env` to GitHub or share your secret key.

### 6. Initialize the database

Run:

```bash
python manage.py migrate
```

Django will create a new local SQLite database.

Our GitHub repository does not include the existing database, so each collaborator starts with their own database.

### 7. Run UniTrack

```bash
python manage.py runserver
```

Open your browser and visit:

http://127.0.0.1:8000/

Click Register to create your own account.

### 8. Verify the application

You should be able to access:

- Dashboard: http://127.0.0.1:8000/
- Courses: http://127.0.0.1:8000/courses/
- Assignments: http://127.0.0.1:8000/assignments/
- Study Planner: http://127.0.0.1:8000/planner/
- GPA Calculator: http://127.0.0.1:8000/grades/

The GPA Calculator was added through approved change request CR-01.

The user interface follows the "Calm Workspace" design (navy sidebar, Inter and Space Grotesk fonts, shared `ut-` styles in `dashboard/static/dashboard/style.css`).

### 9. Run the tests

Stop the server using Ctrl + C, then run:

```bash
python manage.py check
python manage.py test
```

The project has 50 automated tests, all of which should pass.

### 10. Working together through GitHub

Before making changes, create your own branch:

```bash
git switch -c feature/your-feature-name
```

After editing and testing:

```bash
git add .
git commit -m "Describe your changes"
git push -u origin feature/your-feature-name
```

Then open GitHub and create a **Pull Request** into `main`.

We'll review the changes before merging them to avoid conflicts.

**Important:** Never commit `.env`, `db.sqlite3`, `.venv`, or any passwords. Also, do not commit directly to `main` without coordinating with the team.
