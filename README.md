# 🛠️ HelpDeskPro — Ticket & Support Management API

**Author:** [TTanoz](https://github.com/TTanoz)  
**Stack:** FastAPI • SQLAlchemy 2.0 • Alembic • PostgreSQL • JWT Auth • Role-Based Access Control • Audit Logging

---

## 🚀 Overview

HelpDeskPro is a **modern help desk and ticket management API**, designed for organizations that need a simple yet robust system for handling user requests, internal issue tracking, and audit-compliant logging.

Built with **FastAPI** and **SQLAlchemy 2.0**, the project emphasizes:

- Secure authentication via **JWT**
- Fine-grained **role-based access control (RBAC)**
- Detailed **audit middleware** for all critical write operations
- Modular **repository + service architecture**
- PostgreSQL persistence and Alembic migrations

---

## 📁 Project Structure

```
app/
 ├── core/
 │    ├── config.py
 │    ├── rbac.py
 │    └── security.py
 ├── db/
 │    ├── base.py
 │    └── session.py
 ├── middleware/
 │    └── audit_middleware.py
 ├── models/
 |    ├── __init__.py
 |    ├── enums.py
 │    ├── user.py
 │    ├── ticket.py
 │    ├── comment.py
 │    ├── attachment.py
 │    └── audit_log.py
 ├── repositories/
 │    ├── user_repo.py
 │    ├── ticket_repo.py
 │    ├── comment_repo.py
 │    ├── attachment_repo.py
 │    └── audit_repo.py
 ├── services/
 │    ├── user_service.py
 │    ├── ticket_service.py
 │    ├── comment_service.py
 │    ├── metrics_service.py
 │    └── audit_service.py
 ├── routers/
 │    ├── auth.py
 │    ├── users.py
 │    ├── tickets.py
 │    ├── comments.py
 │    ├── attachments.py
 │    ├── attachments_delete.py
 │    └── metrics.py
 ├── schemas/
 |    ├── common.py
 |    ├── enums.py
 │    ├── user.py
 │    ├── ticket.py
 │    ├── comment.py
 │    ├── attachment.py
 │    └── audit_log.py
 └── main.py
 └── deps.py
```

---

## ⚙️ Features

✅ **User & Role Management**

- Roles: `admin`, `agent`, `customer`
- Admins can assign, close, or reassign tickets
- Agents can view their own or assigned tickets
- Customers can view their own tickets only

✅ **Ticket System**

- CRUD endpoints for tickets, comments, and attachments
- Ticket statuses and priorities (`open`, `in_progress`, `resolved`, `closed`)

✅ **Authentication**

- JWT-based login/register system (`/auth/login`, `/auth/register`)
- Password hashing with `bcrypt`

✅ **Audit Logging**

- Custom middleware logs every `POST/PUT/PATCH/DELETE` request
- Sensitive fields automatically masked (`password`, `token`, etc.)
- Correlation ID (`X-Request-ID`) added to each response
- Logs saved to both stdout and PostgreSQL `audit_logs` table

✅ **Metrics**

- Simple API health and performance metrics endpoints

---

## 🧩 Installation

### 1️⃣ Clone the repository

```bash
git clone https://github.com/TTanoz/HelpDeskPro.git
cd HelpDeskPro
```

### 2️⃣ Create virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Configure environment

Create a `.env` file in the project root:

```
DATABASE_URL=postgresql+psycopg2://postgres:yourpassword@localhost:5432/helpdeskpro
SECRET_KEY=changeme
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 🗄️ Database Setup (Alembic)

```bash
alembic upgrade head
```

If you’re starting fresh:

```bash
alembic stamp base
alembic revision --autogenerate -m "init schema"
alembic upgrade head
```

---

## 🧱 Run the API

```bash
uvicorn app.main:app --reload
```

Then visit:

- Interactive Docs → [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc → [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🔍 Example Endpoints

### Register & Login

```http
POST /auth/register
POST /auth/login
```

### Create a Ticket

```http
POST /tickets
Authorization: Bearer <token>
{
  "title": "Login bug",
  "description": "User cannot log in with valid credentials",
  "priority": "high"
}
```

### Change Password (Audit Example)

```http
PATCH /users/me
{
  "username": "customer",
  "old_password": "oldpass",
  "new_password": "newpass"
}
```

✅ The audit log will automatically mask password fields:

```json
{
  "type": "audit",
  "path": "/users/me",
  "method": "PATCH",
  "user_id": 3,
  "request_body": {
    "username": "customer",
    "old_password": "***",
    "new_password": "***"
  }
}
```

---

## 🧠 Future Enhancements

- [ ] Add pytest-based integration tests
- [ ] Implement background jobs for metrics
- [ ] Admin dashboard (React or Next.js)
- [ ] CI/CD with GitHub Actions
- [ ] Docker Compose setup

---

## 🧑‍💻 Author

**TTanoz**  
💼 Backend Developer  
🔗 [github.com/TTanoz](https://github.com/TTanoz)

---

> “Secure, auditable, and fast — because every help desk deserves a backend that never lies.”
