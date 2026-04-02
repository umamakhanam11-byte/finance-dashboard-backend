# Finance Data Processing and Access Control Backend

## Overview

This project is a backend system for a finance dashboard application.  
It supports user management, role-based access control, financial record management, and analytical dashboard summaries.

The system is built using:

- Python
- Flask
- Flask-SQLAlchemy
- SQLite

The goal of this project is to demonstrate backend architecture design, business logic implementation, access control enforcement, and data processing capabilities.

---

## Features

### 1. User and Role Management

The system supports three roles:

- **Admin**
  - Can create, update, and delete financial records
  - Can manage users
  - Full access to dashboard analytics

- **Analyst**
  - Can view financial records
  - Can access dashboard summaries

- **Viewer**
  - Can only view dashboard summaries

Users have:
- username
- password
- role
- active/inactive status

Access control is enforced using a custom role-based decorator.

---

### 2. Financial Records Management

Each financial record contains:

- Amount
- Type (income or expense)
- Category
- Date
- Notes

Supported operations:

- Create records (Admin only)
- View records (All roles)
- Update records (Admin only)
- Delete records (Admin only)
- Filter records by:
  - type
  - category
  - date

---

### 3. Dashboard Analytics

The dashboard API provides:

- Total income
- Total expenses
- Net balance
- Expense category totals
- Recent activity (latest 5 records)
- Monthly trends (income and expense grouped by month)

This demonstrates backend aggregation logic and business-level data processing.

---

### 4. Access Control

Role-based access is implemented using a decorator that:

- Validates user existence
- Checks active status
- Enforces role permissions
- Returns appropriate HTTP status codes

---

### 5. Validation & Error Handling

The backend includes:

- Required field validation
- Type validation (income/expense)
- Date format validation (YYYY-MM-DD)
- Proper HTTP status codes:
  - 400 – Bad Request
  - 401 – Unauthorized
  - 403 – Forbidden
  - 404 – Not Found

---

## Project Structure

```
finance-backend/
│
├── app.py
├── models.py
├── finance.db
├── requirements.txt
└── README.md
```

---

## Setup Instructions

### 1. Clone the repository

```
git clone <repository-url>
cd finance-backend
```

### 2. Create virtual environment (optional but recommended)

```
python -m venv venv
```

Activate:

Windows:
```
venv\Scripts\activate
```

Mac/Linux:
```
source venv/bin/activate
```

### 3. Install dependencies

```
pip install -r requirements.txt
```

### 4. Run the application

```
python app.py
```

The server will start at:

```
http://127.0.0.1:5000/
```

---

## Design Decisions

- SQLite was chosen for simplicity and ease of setup.
- Flask was selected for lightweight API development.
- SQLAlchemy ORM is used for structured data modeling and persistence.
- Access control is implemented using a custom decorator to keep route logic clean and maintainable.
- Aggregation logic (dashboard summaries and trends) is handled at the backend level to simulate real-world dashboard APIs.

---

## Assumptions

- Authentication is simplified using username in request body/query parameters.
- Password hashing and token authentication are not implemented to keep focus on backend architecture and business logic.
- All records are scoped per user.

---

## Conclusion

This backend demonstrates:

- Structured API design
- Clean data modeling
- Role-based access control
- Aggregated data processing
- Validation and error handling
- Maintainable and organized backend architecture