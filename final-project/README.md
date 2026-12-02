# Project & Task Manager

**INEW 2334 – Advanced Web Programming | Capstone Project**

## Overview

Project & Task Manager is a decoupled web application that allows users to create projects and manage their associated tasks. The backend is a Python Flask REST API that uses SQLAlchemy and SQLite for data storage. The frontend uses HTML5, CSS, and vanilla JavaScript to communicate with the API through asynchronous HTTP requests.

Users can register, log in, and manage their own records. Administrators can view, update, and delete records belonging to all users. The frontend uses a responsive Midnight Terminal theme and dynamically updates records without requiring a full page reload.

## Features

- User registration and login with salted password hashing
- Stateless JWT authentication with a one-hour expiration
- Reusable `@token_required` authentication decorator
- Role-based authorization for regular users and administrators
- Protected CRUD operations for projects and tasks
- Relational database models and cascading task deletion
- Input validation and JSON error responses for application-level errors
- Asynchronous frontend requests using `fetch()` and `async`/`await`
- Dynamic DOM updates, project selection, and task status tracking
- User profile display, logout, and feedback messages
- Responsive dark theme using CSS Grid and Flexbox

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| ORM | Flask-SQLAlchemy |
| Database | SQLite |
| Authentication | PyJWT, Werkzeug password hashing |
| Cross-origin requests | Flask-CORS |
| Configuration | python-dotenv |
| Frontend | HTML5, CSS, vanilla JavaScript |
| Frontend development server | VS Code Live Preview |
| API testing | Thunder Client |

## Application Architecture

The frontend and backend are served independently. The browser communicates with the Flask API using HTTP requests and receives JSON responses. Protected requests include a JWT in the Authorization header.

```mermaid
flowchart TD
    A[Browser / VS Code Live Preview] --> B[HTML, CSS, JavaScript]
    B --> C[fetch / authFetch]
    C -->|HTTP requests and Bearer JWT| D[Flask REST API]
    D --> E[Authentication and authorization]
    E --> F[Project and Task CRUD]
    D -->|JSON responses| B
    F --> G[SQLAlchemy ORM]
    G --> H[(SQLite app.db)]
    B <-->|Store or remove JWT| I[Browser localStorage]
```

Flask-CORS permits the frontend to communicate with the backend when they are served from different origins. The API runs at `http://127.0.0.1:5000/api`; Live Preview serves the frontend on a separate local port.

## Database Design

```mermaid
erDiagram
    USER ||--o{ PROJECT : owns
    USER ||--o{ TASK : owns
    PROJECT ||--o{ TASK : contains

    USER {
        int id PK
        string username UK
        string password_hash
        string role
    }
    PROJECT {
        int id PK
        string title
        text description
        int user_id FK
    }
    TASK {
        int id PK
        string title
        text description
        string status
        int user_id FK
        int project_id FK
    }
```

A user can own multiple projects and tasks. Each task belongs to one project and inherits the ownership of that project. This allows an administrator to create a task under a user's project while keeping the task accessible to its project owner. Deleting a project also deletes its associated tasks through the SQLAlchemy cascading relationship.

Task statuses: `pending`, `in_progress`, and `completed`.

## Project Structure

```text
final-project/
├── backend/
│   ├── .venv/
│   ├── .env
│   ├── .env.example
│   ├── app.py
│   ├── auth.py
│   ├── models.py
│   ├── seed.py
│   ├── requirements.txt
│   └── instance/
│       └── app.db
├── frontend/
│   ├── index.html
│   ├── dashboard.html
│   ├── styles.css
│   └── app.js
├── .gitignore
├── README.md
└── thunder-collection_final.json
```

- `backend/app.py`: Flask configuration, validation, and REST API endpoints.
- `backend/auth.py`: JWT authentication decorator.
- `backend/models.py`: SQLAlchemy database models and relationships.
- `backend/seed.py`: Creates the local administrator account if it does not exist.
- `backend/instance/app.db`: Local SQLite database.
- `frontend/index.html`: Login and registration page.
- `frontend/dashboard.html`: Project and task management dashboard.
- `frontend/styles.css`: Responsive Midnight Terminal theme.
- `frontend/app.js`: Shared API helper, authentication, profile, logout, and project and task CRUD. Page-specific logic runs only when its corresponding HTML elements exist.

The `.venv/`, `.env`, and SQLite database are created locally during setup. Do not commit the virtual environment or private `.env` file. The Thunder Client collection is a separate deliverable to export before submission. The additional dashboard page and seed script support the application while retaining the instructor's backend/frontend layout.

## Installation and Setup

### Prerequisites

- Python 3 and pip
- VS Code
- VS Code Live Preview extension
- Thunder Client extension for API testing

### 1. Create the virtual environment

From the repository root, enter the project directory:

```bash
cd final-project/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure the secret key

```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace the placeholder in `.env` with the generated value:

```ini
SECRET_KEY=your_generated_secret_key
```

Do not commit the actual `.env` file or secret key to GitHub.

### 3. Initialize the database and seed the administrator

```bash
python seed.py
```

The database tables are created automatically when the Flask application initializes. The URI `sqlite:///app.db` resolves to `backend/instance/app.db` through Flask-SQLAlchemy. The seed script creates the administrator account if it does not already exist.

Local demonstration credentials, as defined in `seed.py`:

| Username | Password | Role |
|---|---|---|
| `admin` | `AdminPassword123!` | `admin` |

These are classroom demonstration credentials only. Do not reuse them in a deployed application. Regular user accounts can be created through the registration page.

### 4. Start the backend

```bash
python app.py
```

The backend runs at `http://127.0.0.1:5000`.

Verify it from another terminal:

```bash
curl http://127.0.0.1:5000/api/health
```

Expected response:

```json
{"status":"ok"}
```

### 5. Start the frontend

1. Open the `final-project` folder in VS Code and select `frontend/index.html`.
2. Open the file using the Live Preview extension.
3. Register a regular user or log in with the demonstration administrator.
4. Use the dashboard to create and manage projects and tasks.

Keep the Flask server running while using Live Preview. If the backend address changes, update `API_BASE` in `frontend/app.js`.

## Authentication and Authorization

Registration uses Werkzeug's `generate_password_hash()` to store salted password hashes. Login verifies credentials with `check_password_hash()` and returns a signed JWT containing the user ID and expiration time.

The frontend stores the token in `localStorage` and sends it with protected API requests:

```http
Authorization: Bearer <JWT>
```

The `@token_required` decorator validates the token and retrieves the current user from the database. Authorization uses the user's current database role and record ownership. Public registration always assigns the `user` role, even if a client submits an admin role.

| Operation | Regular user | Administrator |
|---|---|---|
| Create projects | Own records | Own records |
| List and retrieve projects | Own records | All records |
| Update and delete projects | Own records | All records |
| Create tasks | Own projects | Any existing project |
| List and retrieve tasks | Own records | All records |
| Update and delete tasks | Own records | All records |

Logout removes the token from browser storage. An invalid or expired token results in a 401 response and the frontend redirects to the login page for protected requests.

## REST API Documentation

Base URL: `http://127.0.0.1:5000/api`

### Authentication and health

| Method | Endpoint | Authentication | Success status | Description |
|---|---|---|---|---|
| GET | `/health` | Public | 200 | API health check |
| POST | `/register` | Public | 201 | Create a regular user |
| POST | `/login` | Public | 200 | Authenticate and return a JWT |
| GET | `/profile` | JWT | 200 | Return the current user's ID, username, and role |

Registration and login request body:

```json
{
    "username": "demo_user",
    "password": "ExamplePassword123!"
}
```

Registration requires a nonempty username and a password of at least eight characters. Duplicate usernames are rejected.

### Projects

All project endpoints require a valid JWT.

| Method | Endpoint | Success status | Description |
|---|---|---|---|
| GET | `/projects` | 200 | List authorized projects |
| POST | `/projects` | 201 | Create a project |
| GET | `/projects/<id>` | 200 | Retrieve a project |
| PUT | `/projects/<id>` | 200 | Update a project |
| DELETE | `/projects/<id>` | 200 | Delete a project and its associated tasks |

Example POST or PUT request body:

```json
{
    "title": "Home Lab Infrastructure",
    "description": "Manage Linux servers and monitoring services"
}
```

Project titles must be nonempty and at most 100 characters. Description must be a string if supplied. Project ownership is determined by the authenticated user on creation and cannot be reassigned through the update endpoint.

### Tasks

All task endpoints require a valid JWT.

| Method | Endpoint | Success status | Description |
|---|---|---|---|
| GET | `/tasks` | 200 | List authorized tasks |
| POST | `/tasks` | 201 | Create a task within an existing project |
| GET | `/tasks/<id>` | 200 | Retrieve a task |
| PUT | `/tasks/<id>` | 200 | Update a task |
| DELETE | `/tasks/<id>` | 200 | Delete a task |

Example POST request body:

```json
{
    "title": "Install Prometheus",
    "description": "Configure infrastructure monitoring",
    "status": "pending",
    "project_id": 1
}
```

Replace `project_id` with the ID of an existing authorized project. The ID must be a positive integer.

Example PUT request body:

```json
{
    "title": "Install Prometheus",
    "description": "Monitoring deployment completed",
    "status": "completed"
}
```

Task titles must be nonempty and at most 100 characters. The status must be one of the supported values. The parent project and owner cannot be reassigned through the update endpoint.

### Example API responses

Successful project creation (`201 Created`):

```json
{
    "message": "Project created successfully",
    "data": {
        "id": 1,
        "title": "Home Lab Infrastructure",
        "description": "Manage Linux servers and monitoring services",
        "user_id": 2
    }
}
```

Collection GET endpoints return records inside a `data` array. Individual GET endpoints return a record inside a `data` object. Successful deletion returns a confirmation message.

### HTTP status codes

| Code | Meaning | Example |
|---|---|---|
| 200 | OK | Successful login, retrieval, update, or deletion |
| 201 | Created | Successful registration or record creation |
| 400 | Bad Request | Missing fields or invalid input |
| 401 | Unauthorized | Invalid credentials or missing, invalid, or expired JWT |
| 403 | Forbidden | Access to another user's records is denied |
| 404 | Not Found | Requested record does not exist |
| 409 | Conflict | Username already exists |

Example application-level error response:

```json
{"error":"Access denied"}
```

## Frontend Behavior

The authentication page provides registration and login forms. Successful login stores the JWT and redirects to the dashboard. The dashboard asynchronously loads the user's profile, projects, and tasks. Forms are reused for creation and editing, and the lists are refreshed through API requests after successful changes without reloading the page.

The task dropdown is populated from available projects. Task statuses are color-coded, and deleting a project refreshes both lists to reflect cascading deletion. User-supplied text is rendered using `textContent` instead of `innerHTML` to reduce cross-site scripting risk.

## Testing with Thunder Client

Import `thunder-collection_final.json` into Thunder Client. Create or import a named environment and make it active. If using an exported environment, ensure it contains no stale tokens or record IDs. The collection's variable capture tests populate values during execution.

The walkthrough includes tests for registration, login, user profiles, valid and invalid JWTs, CRUD operations, validation, administrator access, cross-user access restrictions, and cascading deletion.

Initialize `testPassword` to `TestPassword123!`, `adminUsername` to `admin`, and `adminPassword` to the local seed password. Leave generated usernames, tokens, and record IDs empty initially. Run requests in dependency order, beginning with registration and login, followed by project and task CRUD, cross-user authorization, and cascading deletion. Negative tests pass when they return their expected error status.

Define the following variables in the named Thunder Client environment:

| Variable(s) | Initial value |
|---|---|
| `testPassword` | `TestPassword123!` |
| `adminUsername` | `admin` |
| `adminPassword` | `AdminPassword123!` |
| `testUsername`, `otherUsername` | Empty; captured on registration |
| `testToken`, `adminToken`, `otherToken` | Empty; captured on login |
| `testProjectId`, `deleteProjectId`, `testTaskId`, `deleteTaskId` | Empty; captured on creation |
| `cascadeProjectId`, `cascadeTaskId1`, `cascadeTaskId2` | Empty; captured on creation |
| `expiredToken` | Generate locally using the command below |

For the expired JWT test, run the following from `final-project/backend/` with its virtual environment activated. Generate a token signed with the secret key of the current installation and paste it into the `expiredToken` environment variable:

```bash
python - <<'PY'
import jwt
from datetime import datetime, timedelta, timezone
from app import app

print(jwt.encode(
    {"user_id": 1, "exp": datetime.now(timezone.utc) - timedelta(hours=1)},
    app.config["SECRET_KEY"],
    algorithm="HS256"
))
PY
```

The expected response for this test is `401 Unauthorized` with `Token has expired`. Regenerate the expired token if the secret key changes. Do not publish the generated token or the application's secret key.

Frontend testing includes registration, login, profile display, logout, responsive layouts, project and task CRUD, administrator visibility, and network error handling.

## Development Scope and Limitations

This application is intended for local classroom use. Flask debug mode and broad CORS configuration are used for development. Before production deployment, disable debug mode, restrict CORS to trusted origins, use HTTPS, replace demonstration credentials with securely provisioned credentials, and review authentication storage and token revocation. The current stateless logout does not revoke previously issued tokens on the server. Tokens expire after one hour.

## Conclusion

This project demonstrates how a relational REST API and a decoupled JavaScript frontend work together. It combines authentication, authorization, database relationships, asynchronous requests, and dynamic user interfaces in one application without requiring a frontend framework.
