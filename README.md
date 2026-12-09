# Task & Project Management System (Python-first)

This starter implements the assignment's core workflow with Django REST Framework, MySQL and React. It uses Django for both the API and overdue-task engine. **Important:** the supplied assignment explicitly requires Laravel 10+ for the main APIs; this Python-only version is a functional alternative, not strict technology-stack compliance.

## 1. Install software
- Python 3.11 or newer
- MySQL Server 8.x and MySQL Workbench
- Node.js LTS (includes npm)
- VS Code
- Git

## 2. Create database
In MySQL Workbench run:
```sql
CREATE DATABASE task_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

## 3. Start backend (Windows PowerShell)
```powershell
cd backend
py -3 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and set DB_PASSWORD to your MySQL password. Then:
```powershell
python manage.py makemigrations tasks
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Backend: http://127.0.0.1:8000/

## 4. Create Admin and User accounts
Register normal user accounts through POST `/api/auth/register/` or Django admin at `/admin/`.
For a role-based Admin account, create the user, then create a UserProfile with role `ADMIN` in Django Admin. Do not expose public role selection in production; registration serializer currently accepts a role for local demonstration and should be restricted before deployment.
Create a normal user with role `USER`.

## 5. Start React frontend
Open a second terminal:
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open http://localhost:5173. Login using a Django user account.

## 6. API endpoints
- POST `/api/auth/register/` - register user
- POST `/api/auth/token/` - obtain JWT (`username`, `password`)
- POST `/api/auth/token/refresh/` - refresh JWT
- GET/POST `/api/projects/` - list/create projects (Admin create)
- GET/POST `/api/tasks/` - list/create tasks (Admin create)
- PATCH `/api/tasks/{id}/` - update task status
- POST `/api/tasks/{id}/close-overdue/` - Admin closes overdue task
- GET `/api/users/` - users list for assignment dropdown

Use header: `Authorization: Bearer <access_token>`.

## 7. Automatic overdue processing
Run once manually:
```powershell
python manage.py mark_overdue
```
For automatic processing on Windows, create a Task Scheduler task that runs every 5 minutes:
- Program: full path to `backend\venv\Scripts\python.exe`
- Arguments: `manage.py mark_overdue`
- Start in: full path to the `backend` folder

Linux cron example (every 5 minutes):
```cron
*/5 * * * * cd /path/to/backend && /path/to/backend/venv/bin/python manage.py mark_overdue
```
A task becomes OVERDUE after its due timestamp if it is neither DONE nor CLOSED. Overdue cannot be moved back to IN_PROGRESS; only Admins can close it.

## 8. Run tests
```powershell
python manage.py test
```

## 9. Git
Create separate repositories if following the assignment's deliverables:
- task-management-backend (Django Python)
- task-management-frontend (React)
The assignment asks for separate Laravel, Django and React repositories. This Python-only project does not provide the Laravel repository.

## Notes before deployment
Set `DEBUG=False`, use a strong SECRET_KEY, configure HTTPS, restrict CORS and ALLOWED_HOSTS, disable public role escalation at registration, use environment secrets, configure database backups and run overdue processing via a scheduler. Add pagination, audit logging and production-grade error handling before real business use.
