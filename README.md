# To-Do List Application

A web-based To-Do List application with an HTML, CSS and JavaScript frontend, a Python FastAPI backend, and a PostgreSQL database.

## Technologies

- Frontend: HTML, CSS, JavaScript
- Backend: Python, FastAPI
- Database: PostgreSQL

## Project structure

```text
TO-DO-LIST-App/
├── frontend/
│   └── TODOLIST/          # HTML pages, CSS and image assets
├── backend/
│   └── python/            # FastAPI application and database models
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       └── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Features

- User signup and login
- Task management
- Task categories, priorities and due dates
- Dashboard with task statistics
- Voice-based task actions
- User profile and activity information

## Prerequisites

- Python 3.10 or newer
- PostgreSQL
- A PostgreSQL database named `to_do_list_app` (or update your connection URL)

## Setup

1. Clone or download this repository.
2. Create and activate a virtual environment inside `backend/python`:

   **Windows (PowerShell):**
   ```powershell
   cd backend/python
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS/Linux:**
   ```bash
   cd backend/python
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set the PostgreSQL connection string as an environment variable. Use the credentials for your own local PostgreSQL installation.

   **Windows PowerShell:**
   ```powershell
   $env:DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/to_do_list_app"
   ```

   **macOS/Linux:**
   ```bash
   export DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/to_do_list_app"
   ```

5. Start the backend from the `backend/python` directory:
   ```bash
   uvicorn main:app --reload
   ```
6. Open `frontend/TODOLIST/home.html` in your browser. The frontend currently sends API requests to `http://127.0.0.1:8000`.

The backend creates tables defined by the SQLAlchemy models when it starts. Your PostgreSQL server and target database must already exist.

## API documentation

When the backend is running, open:

`http://127.0.0.1:8000/docs`

## Configuration and security

- Never commit your `.env` file, database password, or other secrets.
- `.env.example` is a template only; set `DATABASE_URL` locally with your own credentials.
- The database itself is not included in this repository.

## Note

The Java backend and Java-specific dashboard reporting integration have been excluded. Dashboard summary counts are calculated from the tasks already loaded by the Python-backed frontend.
