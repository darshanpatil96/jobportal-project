# ARTISAN — AI-Powered Django Job Portal

ARTISAN is a production-grade Django job portal that connects job seekers with employers. It features a full hiring workflow pipeline, role-based access control, resume parsing, AI-powered skill matching, and a REST API with JWT authentication.

## What ARTISAN Does

- **Job seekers**: browse jobs, apply, track applications, manage profile and saved jobs.
- **Employers**: post jobs, manage applications, run the hiring pipeline (Applied → Screening → Technical → HR → Final Review → Offer → Hired), schedule interviews, view analytics.
- **Platform**: role-based middleware/decorators enforce employer/candidate route separation.

## Main Features

- User authentication & role-based profiles (jobseeker / employer)
- Job listings with filtering, categories, and pagination
- Application workflow: apply, withdraw, re-application prevention
- Hiring pipeline state machine with validation & status history
- Timeline events & notifications for status changes
- Resume parsing and AI-powered match scoring
- REST API (`/api/`) with JWT authentication (SimpleJWT)
- Role-based access middleware (`RoleBasedAccessMiddleware`)
- Admin panel for Django models

## Technology Stack

- **Backend**: Django 5.2
- **Database**: SQLite (dev) / PostgreSQL via `dj-database-url` (production)
- **Authentication**: Django auth + `djangorestframework-simplejwt` (JWT)
- **API**: Django REST Framework + CORS headers
- **Frontend**: Django templates with Tailwind CSS; optional React frontends in `frontend-candidate/` and `frontend-employer/`
- **AI / resume parsing**: PyMuPDF, spaCy, `core/ai/matching_engine.py`, `core/ai/resume_parser.py`
- **Deployment**: Gunicorn, WhiteNoise, Render-compatible (`render.yaml`), `vercel.json`
- **Environment**: `python-decouple`

## Project Structure

```
jobportal-project-main/
├── core/                 # Django app — models, views, services, hiring pipeline, AI
│   ├── ai/               # matching_engine.py, resume_parser.py
│   ├── hiring/           # pipeline.py, timeline.py, interviews.py, notifications.py
│   ├── services/         # workspace, ats, roles
│   ├── migrations/       # DB migrations
│   ├── tests.py, tests_login_redirect.py
│   └── views_*.py, models.py, urls/*.py
├── api/                  # DRF API app — serializers, views, permissions
├── frontend-candidate/   # React + Vite candidate portal
├── frontend-employer/    # React + Vite employer ATS
├── jobportal/            # Django project settings, urls, wsgi, asgi
├── static/               # CSS, JS, images (production assets)
├── templates/            # Django HTML templates (shared, candidate, employer, auth, jobs)
├── png/                  # Illustration assets
├── manage.py
├── requirements.txt
├── .env.example          # Environment template (copy to .env locally)
├── render.yaml           # Render deployment config
├── vercel.json           # Vercel config
└── README.md
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/darshanpatil96/jobportal-project.git
cd jobportal-project
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
Copy `.env.example` to `.env` and fill in your values. **Never commit real secrets.**
```bash
cp .env.example .env
```
Edit `.env`:
```
SECRET_KEY=your-generated-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Generate a secret key:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

5. Apply migrations:
```bash
python manage.py migrate
```

6. Create a superuser:
```bash
python manage.py createsuperuser
```

7. Run the development server:
```bash
python manage.py runserver
```
The application will be available at `http://127.0.0.1:8000/`

## Database Setup & Migrations

Migrations live in `core/migrations/`. Apply them with:
```bash
python manage.py migrate
```

The database is configured via `dj-database-url` with a SQLite default for development. For production, set `DATABASE_URL` in your environment.

## Running Tests

```bash
# Run all core tests
python manage.py test core.tests

# Run login redirect tests
python manage.py test core.tests_login_redirect

# Run everything
python manage.py test
```

## API & AI Functionality

### REST API (`/api/`)
- `api/urls.py` — candidate, employer, shared API namespaces
- JWT token auth via `rest_framework_simplejwt`
- Endpoints include auth token obtain/refresh and candidate/employer resources

### Hiring Pipeline (`core/hiring/pipeline.py`)
- `PipelineService.transition()` validates moves between statuses:
  Applied → Screening → Technical Round → HR Round → Final Review → Offer Sent → Hired
- Terminal statuses: Hired, Rejected, Withdrawn (no further transitions)
- Each transition records `ApplicationStatusHistory`

### Resume Parsing & AI Matching
- `core/ai/resume_parser.py` — PDF/text resume parsing
- `core/ai/matching_engine.py` — skill extraction and match scoring
- `core/services/ats.py` — ATS integration helpers

## Environment Configuration (without secrets)

All settings use `python-decouple` (`config()`). Required variables:

| Variable | Purpose | Default / Example |
|----------|---------|-------------------|
| `SECRET_KEY` | Django signing key | generate with `get_random_secret_key()` |
| `DEBUG` | Debug mode | `True` (dev) / `False` (prod) |
| `ALLOWED_HOSTS` | Allowed hostnames | `localhost,127.0.0.1` |
| `DATABASE_URL` | Production DB connection | `sqlite:///db.sqlite3` (dev default) |
| `CSRF_TRUSTED_ORIGINS` | CSRF trusted origins | `https://*.onrender.com` |
| `CORS_ALLOWED_ORIGINS` | CORS origins | `http://localhost:3000,http://localhost:5173` |
| `EMAIL_BACKEND` | Email backend | console backend (dev) |
| `DEFAULT_FROM_EMAIL` | From email address | `noreply@jobportal.local` |

## Admin Panel

Access at `/admin/` with your superuser credentials. Manages Users, Jobs, Applications, Workspaces, and more.

## License

MIT License