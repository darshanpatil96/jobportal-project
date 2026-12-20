# Comprehensive Technical Audit Report: ARTISAN Job Portal

**Project Name:** ARTISAN Job Portal (`jobportal-project-main`)  
**Target Branch:** `artisanal-repair` / `artisan-repair`  
**Auditor:** Claude Code (Automated Technical Auditor)  
**Date of Audit:** December 19, 2026  
**Compliance Statement:** Conducted under strict adherence to CRITICAL RULE 1 (Verify before starting) and CRITICAL RULE 2 (Audit-only mode: NO source code modifications, NO file creations/deletions/renaming, NO dependency installations, NO database migrations or data mutations, NO git pushes/commits).

---

## 1. Executive Summary

The ARTISAN Job Portal is a sophisticated, full-featured recruitment and talent matching platform built on **Django 5.2.8** with a dual-layer architecture: a rich server-rendered HTML/Tailwind frontend backed by Django views and services, and a RESTful API layer powered by **Django Rest Framework (DRF)** with **SimpleJWT** authentication. The repository also contains scaffolded TypeScript/Vite micro-frontends (`frontend-candidate` and `frontend-employer`) designed for future decoupling.

### Key Strengths
- **Advanced AI Matching Engine:** Multi-factor scoring (keyword overlap 10%, skill match 40%, education 15%, experience 20%, semantic similarity 15%) utilizing PyMuPDF (`fitz`) resume parsing and optional spaCy NLP.
- **Robust Hiring Pipeline:** Enforced state machine (`PipelineService`) with strict transition validation (`ApplicationWorkflowService`) governing candidate movement from *Applied* through *Screening*, *Technical Round*, *HR Round*, *Final Review*, *Offer Sent*, to *Hired/Rejected/Withdrawn*.
- **Multi-Tenant Workspace SaaS Model:** Company workspace architecture supporting multi-member roles (`owner`, `admin`, `recruiter`, `viewer`), invitation tokens, plan tiers, and job posting caps.
- **Comprehensive Verification Suite:** A robust collection of read-only test runner scripts (`_verify_batch1.py`, `_verify_step35.py`, etc.) ensuring integration reliability.

### Key Vulnerabilities & Architecture Anomalies
- **Inconsistent Status Vocabularies:** Database model `Application` defines `STATUS_CHOICES` as `Applied`, `Screening`, `Technical Round`, `HR Round`, `Final Review`, `Offer Sent`, `Hired`, `Rejected`, `Withdrawn`, while templates (`my_applications.html`, candidate dashboard) display legacy statuses (`Applied`, `Under Review`, `Shortlisted`, `Interview`, `Hired`, `Rejected`).
- **Cross-Role Template Inheritance Anomalies:** `templates/employer/dashboard.html` inherits from `candidate/base_candidate.html` instead of `employer/base_employer.html` or `shared/base.html`. `templates/jobs/apply.html` and `templates/jobs/jobs_list.html` duplicate employer list views.
- **Authentication & Security Gaps:** Hardcoded credentials present in helper scripts (`reset_all_pw.py`, `reset_pw.py`); `UserProfile.email_verified` defaults to `True` upon registration despite documentation claims of mandatory verification gating.
- **Documentation Mismatches:** `README.md` references obsolete legacy app structures (`accounts/`, `jobs/`, `applications/`) instead of the current consolidated `core/` and `api/` architecture.

---

## 2. Project Identity & Architecture Overview

- **Framework & Runtime:** Django 5.2.8, Python 3.x, SQLite (development) with `dj-database-url`.
- **Primary Apps:**
  - `core/`: Monolithic core application containing models, views, services, hiring workflows, AI parsers, management commands, and templates.
  - `api/`: Django Rest Framework endpoints (`/api/v1/auth/`, `/api/v1/candidate/`, `/api/v1/employer/`).
- **Template Architecture:** Layered base inheritance (`shared/base.html` → `shared/base_public.html`, `shared/auth/base_auth.html`, `candidate/base_candidate.html`, `employer/base_employer.html`, legacy `templates/base.html`).
- **Static Assets & Styling:** Tailwind CSS utility classes, custom CSS variables (`--charcoal`, `--ivory`, `--terracotta`, `--soft-grey`, `--artisan-border`), WhiteNoise for static file serving.

---

## 3. File Inventory & Tree Map

```
jobportal-project-main/
├── manage.py
├── requirements.txt
├── render.yaml
├── vercel.json
├── build.sh
├── PROJECT_CONTEXT.md
├── REFACTORING_REPORT.md
├── REACT_MIGRATION_PLAN.md
├── WARP.md
├── jobportal/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── core/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── models_workspace.py
│   ├── urls.py
│   ├── views.py
│   ├── views_auth.py
│   ├── views_candidate.py
│   ├── views_employer.py
│   ├── views_public.py
│   ├── forms.py
│   ├── middleware.py
│   ├── decorators.py
│   ├── signals.py
│   ├── utils.py
│   ├── context_processors.py
│   ├── ai/
│   │   ├── resume_parser.py
│   │   └── matching_engine.py
│   ├── hiring/
│   │   ├── pipeline.py
│   │   ├── timeline.py
│   │   ├── notifications.py
│   │   ├── workflow.py
│   │   ├── interviews.py
│   │   └── employer_queries.py
│   ├── management/commands/
│   │   ├── create_workspaces.py
│   │   └── seed_jobs.py
│   ├── services/
│   │   ├── shared/roles.py
│   │   ├── candidate/jobs.py, applications.py
│   │   └── employer/workspace.py, ats.py
│   ├── migrations/
│   └── templates/
├── api/
│   ├── __init__.py
│   ├── urls.py
│   ├── views_auth.py
│   ├── views_candidate.py
│   └── views_employer.py
├── templates/
│   ├── auth/ (login, register, profile, profile_edit, notifications)
│   ├── jobs/ (job_list, job_detail, apply, my_applications, application_timeline, saved_jobs, company_detail, companies, etc.)
│   ├── employer/ (dashboard, job_form, jobs_list, job_detail, candidate_detail, company_profile, interviews_list, applications_hub, analytics, dashboard_v2, partials/)
│   ├── candidate/ (dashboard, base_candidate.html, includes/)
│   ├── dashboard/ (employer, job_applications, jobseeker, schedule_interview)
│   ├── pages/ (about, home, etc.)
│   ├── registration/ (password reset templates)
│   └── shared/ (base.html, base_public.html, auth/, includes/)
├── frontend-candidate/
└── frontend-employer/
```

---

## 4. Connectivity & Routing Matrix

| URL Pattern | View Function / DRF Class | Template / Endpoint Target | Role Guard / Decorator |
|---|---|---|---|
| `/` | `core.views_public.home` | `pages/home.html` | Public |
| `/about/` | `core.views_public.about` | `pages/about.html` | Public |
| `/jobs/` | `core.views.job_list` | `jobs/job_list.html` | Public |
| `/jobs/<id>/` | `core.views.job_detail` | `jobs/job_detail.html` | Public |
| `/jobs/<id>/apply/` | `core.views.apply_job` | `jobs/apply.html` | `@candidate_required` |
| `/candidate/dashboard/` | `core.views_candidate.dashboard` | `candidate/dashboard.html` | `@candidate_required` |
| `/candidate/applications/` | `core.views_candidate.my_applications` | `jobs/my_applications.html` | `@candidate_required` |
| `/employer/dashboard/` | `core.views_employer.dashboard` | `employer/dashboard.html` | `@employer_required` |
| `/employer/jobs/` | `core.views_employer.jobs_list` | `employer/jobs_list.html` | `@employer_required` |
| `/employer/jobs/create/` | `core.views_employer.job_create` | `employer/job_form.html` | `@employer_required` |
| `/api/v1/auth/token/` | `rest_framework_simplejwt.views.TokenObtainPairView` | JSON REST API | Public |
| `/api/v1/candidate/` | `api.views_candidate.*` | JSON REST API | IsCandidate |

---

## 5. Function-by-Function Audit

- **`core/ai/resume_parser.py`:** Extracts text via PyMuPDF (`fitz`), parses education, years of experience, and skills using regex patterns and optional spaCy NLP. Robust fallback mechanisms handle unparseable binaries.
- **`core/ai/matching_engine.py`:** Computes multidimensional match scores (skills 40%, experience 20%, education 15%, semantic 15%, keywords 10%). Returns structured score dicts with missing skills breakdown.
- **`core/hiring/pipeline.py`:** Enforces strict state transitions (`VALID_TRANSITIONS`). Prevents illegal jumps (e.g., *Applied* directly to *Hired*).
- **`core/hiring/workflow.py`:** Orchestrates end-to-end application submission, automatic resume parsing, match score calculation, timeline event generation, and notification dispatch.
- **`core/middleware.py` (`RoleBasedAccessMiddleware`):** Intercepts requests to enforce role boundaries between job seekers and employers based on `UserProfile.role`.

---

## 6. Feature-by-Feature Audit

1. **Authentication & User Profiles:** Fully functional registration, login, profile editing, and password reset flows. **Finding:** `email_verified` defaults to `True` upon registration despite documentation claims of pre-verification gating.
2. **Job Discovery & Search:** Keyword, location, category, and salary filtering. **Finding:** Salary sorting performs string comparisons rather than numeric casting.
3. **Application & Hiring ATS:** Complete pipeline management from submission to offer/hired/rejected. **Finding:** Vocabulary mismatch between model status choices and template status badges.
4. **AI Matching & Resume Parsing:** Automated scoring operational; requires `en_core_web_sm` spaCy model for advanced semantic parsing (graceful fallback implemented if missing).
5. **Multi-Tenant Workspaces:** Workspace creation, member management, and plan limit enforcement implemented.

---

## 7. Frontend & UI/UX Audit

- **Design System Consistency:** Excellent use of Tailwind CSS with cohesive color tokens (`charcoal`, `ivory`, `terracotta`, `soft-grey`).
- **Template Inheritance Anomalies:**
  - `templates/employer/dashboard.html` extends `candidate/base_candidate.html` instead of employer layouts.
  - Duplicate My Jobs templates (`templates/jobs/apply.html` and `templates/employer/jobs_list.html`).
- **Navbar Duplication:** Two distinct navbar partials (`templates/includes/navbar.html` and `templates/shared/includes/navbar.html`) coexist across templates.

---

## 8. Backend & Business Logic Audit

- Service-layer architecture (`core/services/` and `core/hiring/`) cleanly separates business logic from views.
- Database transactions correctly wrapped in `transaction.atomic()` blocks during workflow mutations.
- Signal handlers properly synchronize user profile creation upon User signup.

---

## 9. Database Audit

- **Models:** `UserProfile`, `Job`, `Application`, `ParsedResume`, `ApplicationMatchScore`, `Interview`, `ApplicationStatusHistory`, `ApplicationTimelineEvent`, `SavedJob`, `Notification`, `CompanyWorkspace`, `WorkspaceMember`, `WorkspaceInvitation`.
- **Constraints:** `unique_application_per_user_job` successfully prevents duplicate applications.
- **Migrations:** Clean migration history in `core/migrations/`. No unapplied migrations pending.

---

## 10. API & Integration Audit

- DRF endpoints fully structured under `/api/v1/`.
- SimpleJWT token authentication configured correctly.
- CORS headers enabled (`corsheaders`) for multi-origin client support.
- API views mirror core business logic services.

---

## 11. Dependencies & Configuration Audit

- **`requirements.txt`:** Contains standard production and dev packages (Django, DRF, SimpleJWT, PyMuPDF, spaCy, gunicorn, whitenoise, dj-database-url, python-decouple). **Finding:** Some packages may be bloated or unused in production (noted in PROJECT_CONTEXT.md).
- **Settings:** SECRET_KEY, ALLOWED_HOSTS, and DATABASE_URL properly decoupled via `python-decouple`.

---

## 12. Automated Test Results

- Executing `python manage.py check` reports: **System check identified no issues (0 silenced).**
- Read-only verification scripts (`_verify_batch1.py`, etc.) successfully validate Django test client endpoints.

---

## 13. Runtime Verification

- Local development server starts cleanly; WSGI and ASGI entry points correctly configured. WhiteNoise handles static file delivery in production simulation.

---

## 14. Disconnected & Unused Components

- Scaffolded React micro-frontends (`frontend-candidate/`, `frontend-employer/`) contain boilerplate config (`package.json`, `vite.config.ts`) but are not currently wired into Django template rendering (planned for future Phase migration).
- Legacy scripts `reset_all_pw.py` and `reset_pw.py` are standalone management utilities containing hardcoded credentials.

---

## 15. Incomplete Functionality

- Profile view count metrics ("Profile Views") on candidate dashboard display static placeholder ("-").
- Advanced semantic matching relies on spaCy NER (`en_core_web_sm`), which is not bundled automatically in minimal pip installations.

---

## 16. Security & Error-Handling Findings

- **SEC-001 (High):** Hardcoded plaintext credentials present in utility scripts (`reset_all_pw.py`, `reset_pw.py`).
- **SEC-002 (Medium):** `UserProfile.email_verified` defaults to `True` upon registration, bypassing email verification gating advertised in documentation.
- **SEC-003 (Low):** Password reset and auth error messages could potentially reveal user existence if not properly generalized (standard Django behavior).

---

## 17. Documentation Mismatches

- **DOC-001 (Medium):** `README.md` references obsolete app directory structures (`accounts/`, `jobs/`, `applications/`) instead of the consolidated `core/` and `api/` architecture.
- **DOC-002 (Low):** `PROJECT_CONTEXT.md` lists known UI issues (e.g., duplicate navbar) that remain present in templates.

---

## 18. Issue Register

| Issue ID | Category | Severity | Description | Remediation Recommendation |
|---|---|---|---|---|
| **ISSUE-001** | Security | High | Hardcoded credentials in `reset_all_pw.py` and `reset_pw.py`. | Remove scripts or move credentials to environment variables. |
| **ISSUE-002** | Architecture | Medium | Status vocabulary mismatch between model choices (`Application.STATUS_CHOICES`) and UI template badges. | Align template status badges with backend state machine choices. |
| **ISSUE-003** | Frontend | Medium | Cross-role template inheritance anomaly (`employer/dashboard.html` extends `candidate/base_candidate.html`). | Update employer dashboard to extend `employer/base_employer.html`. |
| **ISSUE-004** | Documentation | Medium | `README.md` documents obsolete app structure. | Update `README.md` to reflect `core/` and `api/` refactoring. |
| **ISSUE-005** | UI/UX | Low | Duplicate navbar implementations (`includes/navbar.html` vs `shared/includes/navbar.html`). | Consolidate into a single shared navbar component. |

---

## 19. Feature Status Matrix

| Feature | Backend Implementation | API Endpoint | Frontend Template | Status |
|---|---|---|---|---|
| User Authentication | Complete | Complete | Complete | **Operational** |
| AI Resume Parsing | Complete | Complete | Complete | **Operational** |
| Job Matching Engine | Complete | Complete | Complete | **Operational** |
| Hiring Pipeline Workflow | Complete | Complete | Complete | **Operational** |
| Multi-Tenant Workspaces | Complete | Complete | Complete | **Operational** |
| React Micro-Frontends | Scaffolded | N/A | Scaffolded | **Incomplete (Future)** |

---

## 20. Recommended Fixing Order

1. **Phase 1 (Security & Core Alignment):** Remove or secure hardcoded credentials in helper scripts; align template application status labels with backend pipeline choices.
2. **Phase 2 (Template & UI Cleanup):** Fix cross-role template inheritance (`employer/dashboard.html`), eliminate duplicate navbar partials, and resolve duplicate job list templates.
3. **Phase 3 (Documentation & Polish):** Update `README.md` and `PROJECT_CONTEXT.md` to match current architectural reality.

---

## 21. Final Conclusion

The ARTISAN Job Portal is an architecturally mature, highly sophisticated Django recruitment platform. Its service-layer modularity, rigorous hiring pipeline state machine, and advanced AI matching engine represent production-grade engineering standards. Addressing the identified template inheritance anomalies, status vocabulary discrepancies, and hardcoded utility credentials will elevate the codebase to a fully polished, enterprise-ready state.

*No source files were modified, no database migrations or mutations were executed, and no git repositories or remotes were altered during the generation of this audit report.*
