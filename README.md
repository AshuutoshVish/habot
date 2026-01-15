# Habot Employee Management API
A secured REST API built with FastAPI to manage employees in a company.
Supports CRUD operations, JWT authentication, filtering, pagination, and automated testing.

---

## 🚀 Features
- Token-based authentication (JWT)
- Create, Read, Update, Delete employees
- Filtering by department and role
- Pagination (10 records per page)
- Input validation and proper HTTP status codes
- Swagger API documentation
- Automated tests using Pytest

---

## 🛠 Tech Stack
- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication
- Pytest

---

## ⚙️ Setup Instructions

### 1. Clone project
```bash
git clone https://github.com/AshuutoshVish/habot.git
cd habot

```
### 2. Create and activate virtual environment
```
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### Install dependencies
```
pip install -r requirements.txt
```

### Run the application
```
uvicorn app.main:app --reload
```

### API Documentation / Swagger
```
http://127.0.0.1:8000/docs
```

