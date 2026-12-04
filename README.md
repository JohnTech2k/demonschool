# Demon School API

A beginner-friendly mock School Management REST API built with **Python 3.12**, **FastAPI**, **SQLite**, and **SMTP** (mocked by default).

## Setup

1. Create and activate a Python 3.12 virtual environment:
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

3. Create your `.env` file from the example:
   ```powershell
   Copy-Item .env.example .env
   ```

4. Run the server:
   ```powershell
   uvicorn app.main:app --reload
   ```

5. Open Swagger API documentation:
   - http://127.0.0.1:8000/docs

## Endpoints

- `POST /students` — Register a student (name, class, parent email)
- `GET /students` — View registered students (optional `?class_name=...` filter)
- `POST /notifications/holiday` — Send school holiday announcement to parents
- `POST /notifications/homework` — Send homework notification to parents
- `POST /notifications/general` — Send general announcement to parents
