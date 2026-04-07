# Finance Dashboard Backend

A role-based finance dashboard backend built with Django, Django REST Framework, and PostgreSQL.
This backend supports user and role management, financial records CRUD, dashboard-level analytics,
and enforces access control at the API layer based on user roles.

---

## Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.11 |
| Web Framework | Django | 5.2 |
| API Framework | Django REST Framework | 3.17 |
| Database | PostgreSQL | 16 |
| Filtering | django-filter | 25.2 |
| DB Adapter | psycopg2-binary | 2.9.11 |

---

## Project Structure

```
finance_dashboard/
├── manage.py
├── README.md
├── config/
│   ├── __init__.py
│   ├── settings.py          # All project settings, DRF config, DB config
│   ├── urls.py              # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── accounts/
│   ├── __init__.py
│   ├── models.py            # Custom User model with VIEWER/ANALYST/ADMIN roles
│   ├── admin.py             # User admin registration
│   ├── apps.py
│   ├── migrations/
│   └── api/
│       ├── __init__.py
│       ├── permissions.py   # Role-based permission classes
│       ├── serializers.py   # UserSerializer, UserCreateSerializer
│       ├── views.py         # UserViewSet with activate/deactivate actions
│       └── urls.py          # accounts API URL routing
├── finance/
│   ├── __init__.py
│   ├── models.py            # Category and FinancialRecord models
│   ├── admin.py
│   ├── apps.py
│   ├── migrations/
│   ├── services/
│   │   ├── __init__.py
│   │   └── analytics.py     # Aggregation logic — summary, category totals
│   └── api/
│       ├── __init__.py
│       ├── serializers.py   # CategorySerializer, FinancialRecordSerializer
│       ├── filters.py       # Date, type, category filters
│       ├── views.py         # Record/Category ViewSets, Dashboard API views
│       └── urls.py          # finance API URL routing
└── venv/                    # Virtual environment (not committed)
```

---

## Local Development Setup

Follow every step in order. Do not skip any step or run migrations before the custom user model is defined.

### Step 1 — Create project folder and virtual environment

```bash
mkdir finance_dashboard
cd finance_dashboard
python -m venv venv
source venv/Scripts/activate    # Git Bash on Windows
# source venv/bin/activate      # macOS / Linux
```

### Step 2 — Install dependencies

```bash
pip install django djangorestframework psycopg2-binary django-filter
```

### Step 3 — Create Django project and apps

```bash
django-admin startproject config .
python manage.py startapp accounts
python manage.py startapp finance
```

### Step 4 — Configure settings.py

Edit `config/settings.py` with the following:

**INSTALLED_APPS:**
```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework.authtoken",
    "django_filters",
    "accounts",
    "finance",
]
```

**Custom user model — add immediately after INSTALLED_APPS:**
```python
AUTH_USER_MODEL = "accounts.User"
```

**Database:**
```python
import os

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "finance_dashboard"),
        "USER": os.environ.get("DB_USER", "finance_user"),
        "PASSWORD": os.environ.get("DB_PASSWORD", "finance_pass"),
        "HOST": os.environ.get("DB_HOST", "127.0.0.1"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}
```

**DRF config — add at the bottom of settings.py:**
```python
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
}
```

### Step 5 — Define custom User model

Edit `accounts/models.py`:

```python
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        VIEWER = "VIEWER", "Viewer"
        ANALYST = "ANALYST", "Analyst"
        ADMIN = "ADMIN", "Admin"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.VIEWER,
    )

    def is_viewer(self) -> bool:
        return self.role == self.Role.VIEWER

    def is_analyst(self) -> bool:
        return self.role == self.Role.ANALYST

    def is_admin(self) -> bool:
        return self.role == self.Role.ADMIN
```

### Step 6 — Create PostgreSQL database

Open a terminal with psql access:

```bash
psql -U postgres
```

```sql
CREATE DATABASE finance_dashboard;
CREATE USER finance_user WITH PASSWORD 'finance_pass';
GRANT ALL PRIVILEGES ON DATABASE finance_dashboard TO finance_user;
\c finance_dashboard
GRANT ALL ON SCHEMA public TO finance_user;
ALTER DATABASE finance_dashboard OWNER TO finance_user;
\q
```

> Note: The GRANT ON SCHEMA step is required on PostgreSQL 15 and above. Without it,
> migrations will fail with "permission denied for schema public".

### Step 7 — Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 8 — Create superuser

```bash
python manage.py createsuperuser
```

### Step 9 — Set superuser role to ADMIN

The createsuperuser command does not set custom model fields. Set the role manually:

```bash
python manage.py shell
```

```python
from accounts.models import User
u = User.objects.get(username="admin")
u.role = User.Role.ADMIN
u.save()
exit()
```

### Step 10 — Start the development server

```bash
python manage.py runserver
```

Server runs at: http://127.0.0.1:8000

---

## Authentication

All API endpoints require authentication. This backend uses token-based authentication.

### Obtain a token

```
POST /api/auth/token/
Content-Type: application/json

{
  "username": "admin",
  "password": "your_password"
}
```

Response:
```json
{
  "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

### Use the token in requests

Include this header in every API request:

```
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

---

## Role System

Three roles are supported. Role is stored on the User model as a single field.

| Role | Description |
|------|-------------|
| VIEWER | Read-only access to dashboard summary. Cannot access raw records. |
| ANALYST | Read-only access to their own financial records and dashboard. Cannot create, update, or delete. |
| ADMIN | Full access to all records, all users, all categories, and all dashboard data. |

### Access control matrix

| Action | VIEWER | ANALYST | ADMIN |
|--------|--------|---------|-------|
| GET /api/finance/dashboard/summary/ | Yes | Yes | Yes |
| GET /api/finance/dashboard/category-totals/ | Yes | Yes | Yes |
| GET /api/finance/records/ | No | Yes (own only) | Yes (all) |
| POST /api/finance/records/ | No | No | Yes |
| PUT/PATCH /api/finance/records/{id}/ | No | No | Yes |
| DELETE /api/finance/records/{id}/ | No | No | Yes |
| GET /api/finance/categories/ | Yes | Yes | Yes |
| POST/PUT/DELETE /api/finance/categories/ | No | No | Yes |
| GET /api/accounts/users/ | No | No | Yes |
| POST /api/accounts/users/ | No | No | Yes |
| POST /api/accounts/users/{id}/activate/ | No | No | Yes |
| POST /api/accounts/users/{id}/deactivate/ | No | No | Yes |

---

## API Reference

### Authentication

| Method | URL | Auth Required | Description |
|--------|-----|--------------|-------------|
| POST | `/api/auth/token/` | No | Obtain auth token |

---

### User Management

All user management endpoints require ADMIN role.

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/accounts/users/` | List all users (paginated) |
| POST | `/api/accounts/users/` | Create a new user |
| GET | `/api/accounts/users/{id}/` | Retrieve a specific user |
| PUT | `/api/accounts/users/{id}/` | Full update of a user |
| PATCH | `/api/accounts/users/{id}/` | Partial update of a user |
| DELETE | `/api/accounts/users/{id}/` | Delete a user |
| POST | `/api/accounts/users/{id}/activate/` | Set user is_active to true |
| POST | `/api/accounts/users/{id}/deactivate/` | Set user is_active to false |

**Create user request body:**
```json
{
  "username": "analyst1",
  "email": "analyst1@example.com",
  "first_name": "Ana",
  "last_name": "Lyst",
  "role": "ANALYST",
  "password": "SecurePass@123"
}
```

**User response body:**
```json
{
  "id": 2,
  "username": "analyst1",
  "email": "analyst1@example.com",
  "first_name": "Ana",
  "last_name": "Lyst",
  "role": "ANALYST",
  "is_active": true
}
```

> Password is write-only and never returned in any response.

---

### Categories

All authenticated users can view categories. Only ADMIN can create, update, or delete.

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/finance/categories/` | List all categories (paginated) |
| POST | `/api/finance/categories/` | Create a category (Admin only) |
| GET | `/api/finance/categories/{id}/` | Retrieve a category |
| PUT | `/api/finance/categories/{id}/` | Full update (Admin only) |
| PATCH | `/api/finance/categories/{id}/` | Partial update (Admin only) |
| DELETE | `/api/finance/categories/{id}/` | Delete a category (Admin only) |

> A category cannot be deleted if any financial record references it.
> The database enforces this with on_delete=PROTECT.

**Category body:**
```json
{
  "id": 1,
  "name": "Salary",
  "description": "Monthly salary income"
}
```

---

### Financial Records

ANALYST can read their own records only. ADMIN has full CRUD over all records. VIEWER has no access.
Delete is a soft delete — the record is marked as deleted but not removed from the database.

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/finance/records/` | List records |
| POST | `/api/finance/records/` | Create a record (Admin only) |
| GET | `/api/finance/records/{id}/` | Retrieve a record |
| PUT | `/api/finance/records/{id}/` | Full update (Admin only) |
| PATCH | `/api/finance/records/{id}/` | Partial update (Admin only) |
| DELETE | `/api/finance/records/{id}/` | Soft delete (Admin only) |

**Create record request body:**
```json
{
  "amount": "5000.00",
  "type": "INCOME",
  "category": 1,
  "date": "2026-04-01",
  "description": "April salary"
}
```

**Record response body:**
```json
{
  "id": 1,
  "user": 1,
  "amount": "5000.00",
  "type": "INCOME",
  "category": 1,
  "date": "2026-04-01",
  "description": "April salary",
  "created_at": "2026-04-01T10:00:00Z",
  "updated_at": "2026-04-01T10:00:00Z"
}
```

#### Filtering records

All filters can be combined.

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| type | string | `?type=INCOME` | Filter by INCOME or EXPENSE |
| category | integer | `?category=1` | Filter by category ID |
| date_from | date | `?date_from=2026-01-01` | Records on or after this date |
| date_to | date | `?date_to=2026-03-31` | Records on or before this date |

Examples:
```
GET /api/finance/records/?type=INCOME
GET /api/finance/records/?type=EXPENSE&date_from=2026-01-01&date_to=2026-03-31
GET /api/finance/records/?category=1
GET /api/finance/records/?type=INCOME&category=1&date_from=2026-04-01&date_to=2026-04-30
```

---

### Dashboard

All authenticated and active users can access dashboard endpoints regardless of role.
Admins see data across all users. Analysts and viewers see only their own data.

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/finance/dashboard/summary/` | Total income, total expense, net balance |
| GET | `/api/finance/dashboard/category-totals/` | Income and expense broken down by category |

Both endpoints accept optional date range query parameters:

| Parameter | Format | Example |
|-----------|--------|---------|
| from | YYYY-MM-DD | `?from=2026-01-01` |
| to | YYYY-MM-DD | `?to=2026-03-31` |

**Summary response:**
```json
{
  "total_income": 5000.0,
  "total_expense": 1200.0,
  "net_balance": 3800.0
}
```

**Category totals response:**
```json
[
  {
    "category__id": 1,
    "category__name": "Salary",
    "total_income": 5000.0,
    "total_expense": 1200.0
  },
  {
    "category__id": 2,
    "category__name": "Utilities",
    "total_income": 0,
    "total_expense": 300.0
  }
]
```

---

## Error Reference

| HTTP Status | Scenario | Example Response |
|-------------|----------|-----------------|
| 400 | Invalid or missing input field | `{"amount": ["Amount must be positive."]}` |
| 400 | Missing required field | `{"date": ["This field is required."]}` |
| 401 | No token provided | `{"detail": "Authentication credentials were not provided."}` |
| 401 | Invalid or expired token | `{"detail": "Invalid token."}` |
| 403 | Role does not permit the action | `{"detail": "You do not have permission to perform this action."}` |
| 404 | Resource does not exist | `{"detail": "Not found."}` |
| 409 | Deleting a category with existing records | `{"detail": "Cannot delete category with existing records."}` |

---

## Data Models

### User

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | BigInt | PK, auto | |
| username | String(150) | Unique, required | |
| email | String | Optional | |
| first_name | String | Optional | |
| last_name | String | Optional | |
| role | String(20) | Choices: VIEWER, ANALYST, ADMIN | Default: VIEWER |
| is_active | Boolean | | Default: True |
| password | String | Hashed | Never returned in API responses |

### Category

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | BigInt | PK, auto | |
| name | String(100) | Unique, required | |
| description | String(255) | Optional | |

### FinancialRecord

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | BigInt | PK, auto | |
| user | ForeignKey(User) | CASCADE on user delete | Owner of the record |
| amount | Decimal(12,2) | Must be positive | Never float |
| type | String(10) | Choices: INCOME, EXPENSE | |
| category | ForeignKey(Category) | PROTECT — blocks category deletion | |
| date | Date | Required | Date of the transaction |
| description | Text | Optional | |
| is_deleted | Boolean | | Soft delete flag. Default: False |
| created_at | DateTime | Auto on create | |
| updated_at | DateTime | Auto on update | |

**Database indexes on FinancialRecord:**
- `date` — supports date range filters
- `type` — supports INCOME/EXPENSE filters
- `(user, date)` — composite index for per-user date range queries on the dashboard

---

## Design Decisions

### 1. Custom User Model with AbstractUser
`AbstractUser` was chosen over `AbstractBaseUser` because it retains all of Django's built-in
authentication behaviour (login, password hashing, permissions, admin integration) while only
requiring the addition of the `role` field. `AUTH_USER_MODEL` is set before any migration is
run, as required by Django.

### 2. Single Role Field
A single `TextChoices` role field is used instead of Django groups or a many-to-many role table.
This keeps role checks explicit, readable, and fast for this use case. The three role methods
`is_viewer()`, `is_analyst()`, `is_admin()` make permission logic self-documenting.

### 3. Centralised Permission Classes
All role-based logic lives in `accounts/api/permissions.py` as DRF `BasePermission` subclasses.
- `IsAuthenticatedAndActive` — verifies the user is logged in and active
- `IsAdminUserRole` — admin-only endpoints
- `RecordPermission` — the full VIEWER/ANALYST/ADMIN matrix for financial records

Centralising here means changing a business rule requires editing one class, not searching across
multiple views.

### 4. Soft Delete
`FinancialRecord` uses an `is_deleted` boolean flag rather than hard deletion. All queries filter
with `is_deleted=False` by default. Deleted records remain in the database for audit, compliance,
and history purposes. The API never exposes a hard delete route for records.

### 5. Analytics Service Layer
Aggregation logic lives entirely in `finance/services/analytics.py`, isolated from HTTP concerns.
The service functions take a `user` object and optional date range. This makes the logic reusable
from views, management commands, Celery tasks, and tests without any coupling to request objects.
Database-level aggregation via Django ORM `Sum` and `annotate` ensures efficiency at scale.

### 6. DecimalField for Money
All `amount` values use `DecimalField(max_digits=12, decimal_places=2)`. Float types are never
used for monetary values because floating point arithmetic introduces rounding errors that are
unacceptable in financial systems.

### 7. PostgreSQL Indexes
Three indexes are defined on `FinancialRecord`:
- `date` — for date range filters on record listing
- `type` — for INCOME/EXPENSE filters
- `(user, date)` — composite index supporting per-user date-bounded dashboard queries

### 8. on_delete=PROTECT on Category
Deleting a category that still has records referencing it is blocked at the database level.
This prevents silent data integrity violations.

### 9. Token Authentication
DRF token authentication is used for its simplicity in development. The token is issued via
`POST /api/auth/token/` and passed in the `Authorization` header. JWT can replace this in
production if stateless auth across services is needed.

### 10. Pagination
All list endpoints are paginated with a default page size of 50. This prevents large datasets
from causing slow responses or client-side rendering issues.

---

## Assumptions

1. A superuser created with `createsuperuser` must have their `role` set to `ADMIN` manually
   via the Django shell or admin UI. The management command does not accept custom model fields.

2. Categories are shared across all users. Any authenticated user can view categories.
   Only admins can create or modify them.

3. Analysts see only the records they own. Admins see all records across all users.

4. Viewers can access dashboard summary aggregates. These aggregates are computed only from
   their own records, so viewers with no records see zeros.

5. Soft delete is the only deletion mechanism for financial records. No hard delete route
   is exposed to preserve financial history.

6. All datetimes are stored and returned in UTC.

7. The `description` field on financial records is optional and can be left blank.

8. Record ownership is assigned server-side from `request.user`. Clients cannot set or
   override the user field on a record.

---

## Admin Interface

Django admin is available at:

```
http://127.0.0.1:8000/admin/
```

Log in with your superuser credentials. From the admin you can:
- Create and manage users
- Assign and change roles
- Activate or deactivate users
- View and manage categories
- Inspect financial records including soft-deleted ones
