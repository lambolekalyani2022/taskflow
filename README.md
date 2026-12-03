![CI](https://github.com/lambolekalyani@2022/taskflow/actions/workflows/ci.yml/badge.svg)

# TaskFlow

A multi-tenant project management SaaS. Teams create isolated workspaces, invite members with roles, manage projects and tasks, and upgrade plans through a signed-webhook billing flow.

**Live demo:** ADD-LINK-AFTER-DEPLOYING

![Task board](docs/board.png)

## Features

- JWT authentication with automatic token refresh
- Multi-tenant workspaces: every query is scoped to the organization
- Role-based access control: Owner, Admin, Member, Viewer
- Email invitations with expiring tokens
- Projects, tasks (To Do / In Progress / Done), assignees, due dates, comments
- Activity log per workspace
- Plan limits (Free: 3 projects, 5 members) and a billing flow with HMAC-signed webhooks
- Background jobs with Celery and Redis (invite emails, daily due-date reminders)
- 14 automated tests (87% coverage), including tenant isolation tests, run in GitHub Actions

## Tech stack

| Layer | Tools |
|---|---|
| Backend | Django, Django REST Framework, PostgreSQL |
| Async | Celery, Redis |
| Frontend | React (Vite), React Router, Axios |
| DevOps | Docker Compose, GitHub Actions |

## Architecture

```
React (Vite)  --REST/JWT-->  Django REST API  --> PostgreSQL
                                   |
                                   +--> Redis --> Celery worker / beat
```

## Design decisions

- **Shared database, shared schema tenancy:** each tenant-owned table links to an Organization, and every queryset filters by the organization in the URL. Simple and scales well; a schema-per-tenant design would give stronger isolation at higher cost.
- **Roles live on the Membership, not the User**, so one person can be an owner in one workspace and a viewer in another.
- **Billing trusts only signed webhooks:** the browser can never upgrade a plan. The gateway is a mock because Stripe is unavailable in India; swapping in Razorpay means replacing one service module (`billing/gateway.py`).
- **Idempotent webhooks:** processing the same event twice is harmless.

## Run locally

```bash
# backend
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
cp .env.example .env         # then fill in values
python manage.py migrate
python manage.py runserver

# frontend
cd frontend
npm install
npm run dev
```

Or run everything with `docker compose up --build`.

## Tests

```bash
cd backend
pytest --cov=.
```