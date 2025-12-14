# Flask SQLAlchemy Timestamp Bug Fix
SQLAlchemy sessions are not thread-safe

A real-world debugging project demonstrating how to diagnose and fix a common SQLAlchemy issue where database rows were being created **without timestamps** due to incorrect session handling in a background thread.

This project provides a clean, production-ready fix with proper session management, timestamp assignment, and error handling.

---

## Problem This Solves

Many Flask applications use background threads for file uploads, processing tasks, or asynchronous operations.  
However, SQLAlchemy **sessions are not thread-safe**, and when threads try to write to the database using a shared session:

❌ `created_at` and `updated_at` timestamps are not committed  
❌ Records may fail silently  
❌ Connections remain open → causing pool exhaustion  
❌ Data consistency becomes unreliable  

This project reproduces the issue and provides a clean, maintainable fix using best practices.

---

## Core Features

- 🔍 **Reproduces the timestamp bug** caused by incorrect SQLAlchemy session usage
- 🧵 **Thread-safe session creation** using `scoped_session`
- ⏱ **Proper automatic timestamp assignment**
- 🗄 **Centralized database session utility**
- ⚠️ **Full error handling + logging in background tasks**
- 🧪 **Minimal reproducible test case**
- 🧼 **Clean, professional project structure (Flask + SQLAlchemy)**

---

## Why This Matters for Your Project

Businesses rely on correct timestamps for:

- Analytics  
- Audit logs  
- Tracking changes  
- Sorting data  
- Customer activity logs  
- Compliance  

When timestamps fail or become `NULL`, the system becomes unreliable.

This project demonstrates:

### ✔ How to properly fix SQLAlchemy session issues  
### ✔ How to debug background thread database bugs  
### ✔ How to implement clean, reusable session utilities  
### ✔ How to prevent data inconsistency in production  

If your application writes data in threads, Celery workers, async tasks, or any background process — **this fix prevents subtle, hard-to-debug issues.**

---

# 📸 Example Log Output (Optional Screenshot Placeholder)
## API Example Responses

### 🔹 History Endpoint
Shows that timestamps are now correctly stored and retrieved.

![History API Example](./docs/images/running_history.png)

---

### 🔹 Health Check Endpoint
Confirms the application is running and database/session handling is healthy.


![Health Check API Example](./docs/images/running_health_check.png)



## Installation

```bash
git clone https://github.com/nandolabs/flask-sqlalchemy-timestamp-fix
cd flask-sqlalchemy-timestamp-fix
python3 -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Initialize the database:

```bash
python init_db.py
```

Run the Flask application:

```bash
python app.py
```

---

# Example: The Bug

In the original implementation, a background thread attempted to write to the database using the **main Flask SQLAlchemy session**, causing:

```text
created_at = NULL
updated_at = NULL
```

and inconsistent commits.

---

# Example: The Fix

### ❌ Wrong (thread using shared session)

```python
db.session.add(record)
db.session.commit()
```

### ✅ Correct (thread-safe fix)

```python
session = SessionLocal()
try:
    session.add(record)
    session.commit()
except Exception as e:
    session.rollback()
    logger.error(f"Error: {e}")
finally:
    session.close()
```

---

# Project Structure

```text
.
├── app.py
├── db.py
├── models.py
├── worker.py   # background thread
├── init_db.py
└── requirements.txt
```

---

# Extend This Project

This template can be expanded to support:

* Celery / RQ background workers
* File uploads
* Image processing pipelines
* Asynchronous task queues
* Multi-thread or multi-process setups

---

### NandoLabs

Debugging complex backend issues with clarity, precision, and production-quality fixes.
