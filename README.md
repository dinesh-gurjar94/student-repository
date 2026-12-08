# Smart Online Notice Board & Attendance Management System — Premium UI

## Files
- `app.py` — complete Streamlit interface and page routing
- `database.py` — SQLite database and data operations
- `requirements.txt` — Python dependencies
- `database/` — SQLite database is created here automatically

## Run on Windows
Open CMD in this folder, then run:

```cmd
py -3.12 -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If you already created and activated the Python 3.12 `venv`, do not create it again.
Just activate it, install requirements and run the app.

## Admin demo login
- Username: `admin`
- Password: `admin123`

Register student accounts from the Students page. Student ID is their username;
the password is set during registration.

## Included
- Premium navy/purple interface
- Admin dashboard and attendance analytics
- Student registration and account creation
- Attendance: Present / Absent / Late
- Online notices
- Student portal
- Date-filtered attendance reports and CSV export
- SQLite persistent database

## Important
This is an educational/demo project. Change the demo admin password and use secure
password hashing, access controls, HTTPS, backups and secrets management before
using real student data or deploying publicly.
