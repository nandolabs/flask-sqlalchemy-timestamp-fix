# Flask SQLAlchemy Timestamp Fix

A production-quality debugging project demonstrating a real-world issue: **NULL timestamps in SQLAlchemy when writing from background threads**.

This project shows both the buggy pattern and the correct fix, making it an excellent reference for developers dealing with multi-threaded database operations in Flask applications.

---

## Problem This Solves

When background threads (e.g., Celery tasks, file processors, or async workers) write to a database using SQLAlchemy, timestamps often end up as NULL. This happens when:

1. Code bypasses the ORM and uses raw SQL (`engine.execute()`)
2. Background threads don't create proper SQLAlchemy sessions
3. Default values defined in the model never get triggered

This project demonstrates:
- ✅ **The Bug**: How timestamps become NULL when bypassing the ORM
- ✅ **The Fix**: Proper session management and explicit timestamp handling
- ✅ **Best Practices**: Thread-safe database operations in Flask

---

## The Bug Explained

### Buggy Code (What NOT to do):

```python
# ❌ BAD: Bypasses ORM, timestamps will be NULL
with engine.begin() as connection:
    connection.execute(
        text("INSERT INTO processing_history (filename, status, created_at) "
             "VALUES (:filename, :status, NULL)"),
        {"filename": "test.csv", "status": "completed"}
    )
```

**Why it fails:**
- Uses `engine.begin()` instead of a Session
- Raw SQL INSERT bypasses the SQLAlchemy model
- Model's `default=lambda: datetime.now(timezone.utc)` never executes
- Result: `created_at` is NULL in the database

---

## The Fix

### Correct Code (What TO do):

```python
# ✅ GOOD: Uses ORM properly, timestamps are set correctly
db = SessionLocal()
try:
    record = ProcessingHistory(
        filename="test.csv",
        status="completed",
        created_at=datetime.now(timezone.utc)  # Explicitly set
    )
    db.add(record)
    db.commit()
finally:
    db.close()
```

**Why it works:**
- Creates a new `SessionLocal()` for thread-safe access
- Uses the ORM model (`ProcessingHistory`)
- Explicitly sets `created_at` to ensure it's never NULL
- Proper session lifecycle: commit, rollback on error, always close

---

## Tech Stack

- **Python 3.12+**
- **Flask 3.0** - Web framework
- **SQLAlchemy 2.0** - ORM and database toolkit
- **PostgreSQL** - Production database
- **pytest 7.4** - Testing framework
- **uv** - Fast Python package installer (recommended)
- **pyproject.toml** - Modern Python dependency management

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/nandolabs/flask-sqlalchemy-timestamp-fix.git
cd flask-sqlalchemy-timestamp-fix
```

### 2. Install Dependencies with uv

```bash
# Install uv if you haven't already
pip install uv

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install project dependencies
uv pip install -e ".[dev]"
```

**Alternative (using pip):**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

### 3. Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 4. Create PostgreSQL Database

```bash
psql -U postgres
CREATE DATABASE flask_timestamp_db;
\q
```

### 5. Run the Application

```bash
python app/main.py
```

The API will be available at: `http://localhost:5000`

---

## API Usage

### Health Check

```bash
curl http://localhost:5000/api/health
```

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "message": "Flask SQLAlchemy Timestamp Fix Demo"
}
```

---

### Trigger Processing (Fixed Version)

```bash
curl -X POST http://localhost:5000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "data.csv",
    "use_buggy_version": false
  }'
```

**Response:**
```json
{
  "message": "Processing started for data.csv",
  "filename": "data.csv",
  "using_buggy_version": false,
  "note": "Using FIXED version - timestamps will be correct"
}
```

---

### Trigger Processing (Buggy Version - for comparison)

```bash
curl -X POST http://localhost:5000/api/process \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "data.csv",
    "use_buggy_version": true
  }'
```

**Response:**
```json
{
  "message": "Processing started for data.csv",
  "filename": "data.csv",
  "using_buggy_version": true,
  "note": "Using BUGGY version - timestamps will be NULL!"
}
```

---

### View Processing History

```bash
curl http://localhost:5000/api/history
```

**Response:**
```json
{
  "total": 2,
  "records": [
    {
      "id": 1,
      "filename": "data.csv",
      "status": "completed",
      "created_at": "2025-12-08T10:30:45.123456+00:00",
      "error_message": null
    },
    {
      "id": 2,
      "filename": "buggy_data.csv",
      "status": "completed",
      "created_at": null,
      "error_message": null
    }
  ]
}
```

**Notice:** Record #1 (fixed version) has a proper `created_at` timestamp, while record #2 (buggy version) has `null`.

---

### Get Specific Record

```bash
curl http://localhost:5000/api/history/1
```

**Response:**
```json
{
  "id": 1,
  "filename": "data.csv",
  "status": "completed",
  "created_at": "2025-12-08T10:30:45.123456+00:00",
  "error_message": null
}
```

---

## Running Tests

```bash
pytest tests/ -v
```

**Expected Output:**
```
tests/test_timestamp.py::test_timestamp_is_set_with_fixed_method PASSED
tests/test_timestamp.py::test_record_creation_with_error_message PASSED
tests/test_timestamp.py::test_multiple_records_have_unique_timestamps PASSED
tests/test_timestamp.py::test_model_to_dict_serialization PASSED

====== 4 passed in 2.34s ======
```

---

## Project Structure

```
flask-sqlalchemy-timestamp-fix/
├── app/
│   ├── db.py                    # Database engine and session factory
│   ├── models.py                # ProcessingHistory SQLAlchemy model
│   ├── background_worker.py     # Buggy vs Fixed implementations
│   ├── routes.py                # Flask API endpoints
│   └── main.py                  # Application entry point
├── tests/
│   └── test_timestamp.py        # Test suite verifying the fix
├── .env.example                 # Environment variables template
├── pyproject.toml               # Modern Python dependency management (recommended)
├── requirements.txt             # Legacy pip requirements (backward compatibility)
└── README.md                    # This file
```

---

## Key Takeaways

### The Bug

❌ **Bypassing the ORM causes timestamps to be NULL**
- Using `engine.begin()` or `connection.execute()`
- Writing raw SQL instead of ORM models
- Background threads without proper sessions

### The Fix

✅ **Use proper ORM sessions in every thread**
- Create `SessionLocal()` in each thread
- Use ORM models, not raw SQL
- Explicitly set `created_at=datetime.now(timezone.utc)`
- Always close sessions in `finally` blocks

---

## Why This Matters for Your Project

- **Real-world scenario**: Background tasks, async workers, and Celery jobs face this issue
- **Data integrity**: NULL timestamps break audit trails and time-based queries
- **Production-ready**: Shows proper multi-threaded database patterns
- **Easy to extend**: Add to Celery, APScheduler, or any background task system

---

## Extending This Project

You can easily adapt this pattern to:

- **Celery tasks** processing files or emails
- **APScheduler jobs** running periodic database updates
- **FastAPI background tasks** with SQLAlchemy
- **Multi-threaded data importers** or ETL pipelines
- **Real-time analytics workers** writing to databases

---

### NandoLabs

Building high-quality backend services with clarity, performance, and maintainability.