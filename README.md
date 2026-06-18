# Project Management API (RBAC)

Backend API built with FastAPI implementing JWT Authentication, Role-Based Access Control (RBAC), CRUD operations, database migrations, and seed data.

## Features

* JWT Authentication
* Role-Based Access Control (admin, manager, user)
* User Registration and Login
* Project CRUD Operations
* Project Ownership Enforcement
* Status Transition Validation
* SQLite Database
* SQLAlchemy ORM
* Alembic Database Migrations
* Seed Data for Testing
* Swagger/OpenAPI Documentation

## Tech Stack

* FastAPI
* SQLAlchemy
* Alembic
* SQLite
* Pydantic v2
* python-jose
* bcrypt

## Project Structure

```text
app/
├── main.py
├── config.py
├── database.py
├── models/
├── schemas/
├── routers/
├── services/
├── dependencies/

alembic/
alembic.ini
requirements.txt
```

## Setup

### Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Database Migrations

```bash
alembic upgrade head
```

### Seed Sample Data

```bash
python -m app.seed
```

### Start Application

```bash
uvicorn app.main:app --reload
```

## API Documentation

Swagger UI:

http://127.0.0.1:8000/docs

## Seeded Test Users

### Admin

Email:

```text
admin@example.com
```

Password:

```text
Admin123
```

### Manager

Email:

```text
manager@example.com
```

Password:

```text
Manager123
```

### User

Email:

```text
user@example.com
```

Password:

```text
User123
```

## User Roles

### Admin

* Create projects
* Read all projects
* Update all projects
* Delete all projects

### Manager

* Create projects
* Read all projects
* Update all projects
* Cannot delete projects

### User

* Create projects
* Read own projects
* Update own projects
* Cannot access other users' projects
* Cannot delete projects

## Status Transitions

Allowed transitions:

* draft → active
* active → completed
* active → archived
* completed → archived

Invalid transitions return HTTP 400 Bad Request.

## Authentication

JWT tokens contain:

* sub (user id)
* role
* exp (expiration)

All protected endpoints require:

```text
Authorization: Bearer <token>
```
