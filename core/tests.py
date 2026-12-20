from pathlib import Path
import os
from importlib import reload

from django.conf import settings
from django.test import TestCase, SimpleTestCase
from django.urls import reverse
from django.contrib.auth.models import User
from core.models import UserProfile, Job, Application


class RequirementsAndRenderTests(SimpleTestCase):
    """Tests for deployment-related behaviour (requirements + Render).

    These tests are meant to guard against accidentally re‑enabling
    Windows‑only packages in ``requirements.txt`` and to ensure that the
    Django application can be initialised in a Render‑like environment
    where those packages are not installed.
    """

    def _parse_requirements(self):
        """Return normalized, non-comment requirement lines.

        This mimics how tools like ``pip`` treat ``requirements.txt``:
        - ignores empty lines
        - ignores lines starting with ``#`` (comments)
        - strips inline comments that follow a ``#``
        """

        req_path = Path(settings.BASE_DIR) / "requirements.txt"
        requirements = []

        with req_path.open(encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    # Skip empty lines and full-line comments
                    continue

                # Remove any inline comment portion (after a '#')
                if "#" in line:
                    line = line.split("#", 1)[0].strip()

                if line:
                    requirements.append(line)

        return requirements

    def test_requirements_ignore_commented_windows_only_packages(self):
        """Windows-only packages commented out should not appear as requirements."""
        requirements = self._parse_requirements()

        # These are intentionally commented out in requirements.txt
        self.assertNotIn("pypiwin32==223", requirements)
        self.assertNotIn("pywin32==311", requirements)

        # Sanity check: a known, required package should still be present
        self.assertIn("Django==5.2.8", requirements)

    def test_wsgi_application_loads_in_render_like_environment(self):
        """Application should initialise without Windows-only packages on Render.

        We simulate a Render environment by setting a typical environment
        variable and then importing the WSGI application. If any Windows-
        only dependency were required at import time, this would raise.
        """

        # Simulate a Render deployment environment flag
        os.environ.setdefault("RENDER", "true")

        # Import and reload the WSGI module to force Django initialisation
        import jobportal.wsgi  # noqa: WPS433 (import inside function is intentional)

        reload(jobportal.wsgi)

        # Accessing the application attribute ensures initialisation completed
        self.assertIsNotNone(jobportal.wsgi.application)


class AuthViewsTestCase(TestCase):
    def setUp(self):
        self.username = "testuser"
        self.password = "securepassword123"
        self.user = User.objects.create_user(username=self.username, password=self.password)
        self.profile = UserProfile.objects.create(user=self.user, role="jobseeker")

    def test_login_user(self):
        # GET login page
        response = self.client.get(reverse("login"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "auth/login.html")

        # POST valid login credentials
        response = self.client.post(reverse("login"), {
            "username": self.username,
            "password": self.password,
        })
        # login redirects to jobseeker_dashboard for role=jobseeker
        self.assertRedirects(response, reverse("jobseeker_dashboard"))

        # Verify user is logged in
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_profile_retrieval(self):
        # Try to access profile without logging in (should redirect to login)
        response = self.client.get(reverse("profile"))
                # @employer_required redirects non-employers (302), not 302
        self.assertEqual(response.status_code, 302)
        
        # Log in first
        self.client.login(username=self.username, password=self.password)
        
        response = self.client.get(reverse("profile"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "auth/profile.html")
        self.assertContains(response, self.username)

    def test_custom_logout(self):
        # Log in first
        self.client.login(username=self.username, password=self.password)
        
        # Verify user is authenticated
        session = self.client.session
        self.assertIn("_auth_user_id", session)

        # GET logout
        response = self.client.get(reverse("logout"))
        
        # Logout redirects to home
        self.assertRedirects(response, reverse("home"))
        
        # Verify user is logged out (no _auth_user_id in session)
        session = self.client.session
        self.assertNotIn("_auth_user_id", session)
        
        # Verify success message is in response messages
        messages = list(response.wsgi_request._messages)
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "You have been logged out successfully.")


class PipelineServiceTests(TestCase):
    def setUp(self):
        self.employer_user = User.objects.create_user(
            username="employer1", password="pass12345", email="e@test.com"
        )
        self.seeker = User.objects.create_user(
            username="seeker1", password="pass12345", email="s@test.com"
        )
        self.emp_profile = UserProfile.objects.create(
            user=self.employer_user, role="employer", company_name="Acme"
        )
        UserProfile.objects.create(user=self.seeker, role="jobseeker", email_verified=True)
        from core.services.employer.workspace import WorkspaceService
        workspace = WorkspaceService.auto_create_from_profile(self.emp_profile)
        self.job = Job.objects.create(
            employer=self.emp_profile,
            workspace=workspace,
            title="Python Dev",
            company="Acme",
            description="Python Django REST API",
            location="Remote",
            category="Engineering",
            required_skills=["Python", "Django"],
        )
        self.application = Application.objects.create(
            user=self.seeker, job=self.job, status="Applied"
        )

    def test_valid_pipeline_transition(self):
        from core.hiring.pipeline import PipelineService

        PipelineService.transition(
            self.application, "Screening", updated_by=self.employer_user
        )
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, "Screening")
        self.assertTrue(self.application.status_history.exists())

    def test_invalid_pipeline_transition_raises(self):
        from core.hiring.pipeline import PipelineService
        from django.core.exceptions import ValidationError

        with self.assertRaises(ValidationError):
            PipelineService.transition(
                self.application, "Hired", updated_by=self.employer_user
            )

    def test_matching_engine_returns_scores(self):
        from core.ai.matching_engine import MatchingEngineService

        engine = MatchingEngineService()
        result = engine.compute_match(
            self.job.description,
            self.job.category,
            {"skills": ["Python", "Django"], "education": [], "experience": []},
            self.job.required_skills,
        )
        self.assertIn("overall_score", result)
        self.assertGreater(result["overall_score"], 0)


class EmployerPortalTests(TestCase):
    def setUp(self):
        self.employer = User.objects.create_user(
            username="emp_portal", password="pass12345", email="emp@test.com"
        )
        self.profile = UserProfile.objects.create(
            user=self.employer, role="employer", company_name="Test Co", email_verified=True
        )
        self.seeker = User.objects.create_user(username="seeker_p", password="pass12345")
        UserProfile.objects.create(user=self.seeker, role="jobseeker", email_verified=True)

    def test_employer_dashboard_requires_employer_role(self):
        self.client.login(username="seeker_p", password="pass12345")
        response = self.client.get(reverse("employer_dashboard"))
                # @employer_required redirects non-employers (302), not 302
        self.assertEqual(response.status_code, 302)

    def test_employer_dashboard_loads(self):
        self.client.login(username="emp_portal", password="pass12345")
        response = self.client.get(reverse("employer_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "employer/dashboard_v2.html")

    def test_employer_applications_hub(self):
        self.client.login(username="emp_portal", password="pass12345")
        response = self.client.get(reverse("employer_applications"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "employer/applications_hub.html")

    def test_legacy_job_applications_redirects(self):
        from core.services.employer.workspace import WorkspaceService
        workspace = WorkspaceService.auto_create_from_profile(self.profile)
        job = Job.objects.create(
            employer=self.profile,
            workspace=workspace,
            title="Dev",
            company="Test Co",
            description="Python",
            location="Remote",
            category="Tech",
        )
        self.client.login(username="emp_portal", password="pass12345")
        response = self.client.get(reverse("job_applications", kwargs={"job_id": job.id}))
        self.assertRedirects(
            response,
            f"{reverse('employer_applications')}?job={job.id}",
        )


class ApplicationWorkflowIntegrationTest(TestCase):
    """End-to-end test: seeker applies → employer sees it everywhere."""

    def setUp(self):
        # Employer
        self.employer_user = User.objects.create_user(
            username="wf_employer", password="pass12345", email="emp@wf.com"
        )
        self.employer_profile = UserProfile.objects.create(
            user=self.employer_user,
            role="employer",
            company_name="WorkflowCo",
            email_verified=True,
        )
        # Job seeker
        self.seeker_user = User.objects.create_user(
            username="wf_seeker", password="pass12345", email="seek@wf.com"
        )
        self.seeker_profile = UserProfile.objects.create(
            user=self.seeker_user, role="jobseeker", email_verified=True
        )
        # Job — employer is UserProfile, NOT User
        from core.services.employer.workspace import WorkspaceService
        workspace = WorkspaceService.auto_create_from_profile(self.employer_profile)
        self.job = Job.objects.create(
            employer=self.employer_profile,
            workspace=workspace,
            title="Workflow Test Dev",
            company="WorkflowCo",
            description="Python Django developer needed with React and SQL skills",
            location="Remote",
            category="Engineering",
            required_skills=["Python", "Django"],
            status="Open",
        )

    # ── 1. Verify Application creation and field linkage ──────────────
    def test_application_created_with_correct_fields(self):
        app = Application.objects.create(
            user=self.seeker_user,
            job=self.job,
            status="Applied",
            qualification="B.Tech CS",
            phone="1234567890",
        )
        app.refresh_from_db()
        self.assertEqual(app.user, self.seeker_user)
        self.assertEqual(app.job, self.job)
        self.assertEqual(app.status, "Applied")
        # Critical: job.employer is a UserProfile, not a User
        self.assertEqual(app.job.employer, self.employer_profile)
        self.assertIsInstance(app.job.employer, UserProfile)

    # ── 2. Verify employer relationship chain ─────────────────────────
    def test_employer_query_chain(self):
        """Employer(UserProfile) → Job → Application — the canonical path."""
        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        # This is the query pattern used throughout employer views
        found = Application.objects.filter(
            job__employer=self.employer_profile
        )
        self.assertEqual(found.count(), 1)
        self.assertEqual(found.first().id, app.id)

        # WRONG pattern (would fail): filter by User instead of UserProfile
        with self.assertRaises(ValueError):
            Application.objects.filter(
                job__employer=self.employer_user  # type: ignore[arg-type]
            )

    # ── 3. Verify workflow service runs without errors ─────────────────
    def test_workflow_service_creates_artifacts(self):
        from core.models import (
            ApplicationMatchScore,
            ApplicationTimelineEvent,
            Notification,
            ParsedResume,
        )
        from core.hiring.workflow import ApplicationWorkflowService

        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        ApplicationWorkflowService.process_new_application(app)

        # ParsedResume created (skipped status because no PDF)
        self.assertTrue(ParsedResume.objects.filter(application=app).exists())
        parsed = ParsedResume.objects.get(application=app)
        self.assertIn(parsed.parse_status, ("skipped", "success", "failed"))

        # MatchScore created
        self.assertTrue(ApplicationMatchScore.objects.filter(application=app).exists())
        score = ApplicationMatchScore.objects.get(application=app)
        self.assertGreaterEqual(score.overall_score, 0)

        # Timeline events created (applied + resume_parsed + match_computed)
        events = ApplicationTimelineEvent.objects.filter(application=app)
        event_types = set(events.values_list("event_type", flat=True))
        self.assertIn("applied", event_types)
        self.assertIn("resume_parsed", event_types)
        self.assertIn("match_computed", event_types)

        # Notifications for both employer and seeker
        emp_notifs = Notification.objects.filter(user=self.employer_user)
        self.assertTrue(emp_notifs.exists())
        seeker_notifs = Notification.objects.filter(user=self.seeker_user)
        self.assertTrue(seeker_notifs.exists())

    # ── 4. Employer dashboard shows the application ───────────────────
    def test_employer_dashboard_shows_application(self):
        from core.hiring.workflow import ApplicationWorkflowService

        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        ApplicationWorkflowService.process_new_application(app)

        self.client.login(username="wf_employer", password="pass12345")
        response = self.client.get(reverse("employer_dashboard"))
        self.assertEqual(response.status_code, 200)

        # Stats should reflect the application
        self.assertEqual(response.context["stats"]["total_applications"], 1)
        # Recent applications should contain our app
        recent = list(response.context["recent_applications"])
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0].id, app.id)

    # ── 5. Employer applications hub shows the application ────────────
    def test_employer_applications_hub_shows_application(self):
        from core.hiring.workflow import ApplicationWorkflowService

        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        ApplicationWorkflowService.process_new_application(app)

        self.client.login(username="wf_employer", password="pass12345")
        response = self.client.get(reverse("employer_applications"))
        self.assertEqual(response.status_code, 200)

        applications = list(response.context["applications"])
        self.assertEqual(len(applications), 1)
        self.assertEqual(applications[0].id, app.id)
        self.assertEqual(applications[0].user.username, "wf_seeker")
        self.assertEqual(applications[0].job.title, "Workflow Test Dev")
        self.assertEqual(applications[0].status, "Applied")

    # ── 6. Employer applications hub — no status filter hides Applied ─
    def test_hub_no_status_filter_shows_applied(self):
        """Ensure default view (no status filter) includes 'Applied' apps."""
        Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        self.client.login(username="wf_employer", password="pass12345")
        # No status= param → should show all non-withdrawn
        response = self.client.get(reverse("employer_applications"))
        applications = list(response.context["applications"])
        self.assertEqual(len(applications), 1)

    # ── 7. Employer candidate detail page loads ───────────────────────
    def test_employer_candidate_detail_loads(self):
        from core.hiring.workflow import ApplicationWorkflowService

        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        ApplicationWorkflowService.process_new_application(app)

        self.client.login(username="wf_employer", password="pass12345")
        response = self.client.get(
            reverse("employer_candidate_detail", kwargs={"app_id": app.id})
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["application"].id, app.id)
        # Match score should be present
        self.assertIsNotNone(response.context["match_score"])

    # ── 8. Employer job detail shows applicant ────────────────────────
    def test_employer_job_detail_shows_applicant(self):
        from core.hiring.workflow import ApplicationWorkflowService

        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        ApplicationWorkflowService.process_new_application(app)

        self.client.login(username="wf_employer", password="pass12345")
        response = self.client.get(
            reverse("employer_job_detail", kwargs={"job_id": self.job.id})
        )
        self.assertEqual(response.status_code, 200)
        apps = list(response.context["applications"])
        self.assertEqual(len(apps), 1)
        self.assertEqual(apps[0].user.username, "wf_seeker")

    # ── 9. Job seeker my_applications view shows application ──────────
    def test_seeker_my_applications_shows_app(self):
        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        self.client.login(username="wf_seeker", password="pass12345")
        response = self.client.get(reverse("my_applications"))
        self.assertEqual(response.status_code, 200)
        applications = list(response.context["applications"])
        self.assertEqual(len(applications), 1)
        self.assertEqual(applications[0].id, app.id)

    # ── 10. Nulls-last ordering: unscored apps still appear ───────────
    def test_hub_nulls_last_ordering(self):
        """Apps without match scores should still appear, not vanish."""
        # Create app WITHOUT running workflow (so no MatchScore exists)
        app = Application.objects.create(
            user=self.seeker_user, job=self.job, status="Applied"
        )
        self.client.login(username="wf_employer", password="pass12345")
        response = self.client.get(reverse("employer_applications"))
        applications = list(response.context["applications"])
        self.assertEqual(len(applications), 1)
        self.assertEqual(applications[0].id, app.id)

    # ── 11. apply_job view end-to-end via POST ────────────────────────
    def test_apply_job_view_creates_application(self):
        self.client.login(username="wf_seeker", password="pass12345")
        response = self.client.post(
            reverse("apply_job", kwargs={"job_id": self.job.id}),
            {"qualification": "B.Tech", "phone": "9876543210", "experience": "2 years"},
        )
        # Should redirect to job_detail on success
        self.assertRedirects(response, reverse("job_detail", kwargs={"job_id": self.job.id}))

        # Application should exist in DB
        app = Application.objects.get(user=self.seeker_user, job=self.job)
        self.assertEqual(app.status, "Applied")
        self.assertEqual(app.job.employer, self.employer_profile)

        # Now check employer side
        self.client.logout()
        self.client.login(username="wf_employer", password="pass12345")
        response = self.client.get(reverse("employer_applications"))
        applications = list(response.context["applications"])
        self.assertEqual(len(applications), 1)
        self.assertEqual(applications[0].user.username, "wf_seeker")


# STEP 6 � Job Application & Hiring Workflow Tests


class Step6ApplicationWorkflowTests(TestCase):
    def _make_employer_and_job(self, status="Open"):
        from core.services.employer.workspace import WorkspaceService
        employer_user = User.objects.create_user(
            username="s6_emp", password="pass12345", email="e@s6.com"
        )
        emp_profile = UserProfile.objects.create(
            user=employer_user, role="employer", company_name="S6 Co",
            email_verified=True,
        )
        workspace = WorkspaceService.auto_create_from_profile(emp_profile)
        job = Job.objects.create(
            employer=emp_profile,
            workspace=workspace,
            title="S6 Dev",
            company="S6 Co",
            description="Python Django developer",
            location="Remote",
            category="Engineering",
            status=status,
        )
        seeker = User.objects.create_user(
            username="s6_seeker", password="pass12345", email="s@s6.com"
        )
        UserProfile.objects.create(
            user=seeker, role="jobseeker", email_verified=True
        )
        return emp_profile, job, seeker

    def test_successful_application_submission(self):
        _, job, seeker = self._make_employer_and_job("Open")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.post(
            reverse("apply_job", kwargs={"job_id": job.id}),
            {"qualification": "B.Tech", "phone": "9876543210", "experience": "2 years"},
        )
        self.assertRedirects(response, reverse("job_detail", kwargs={"job_id": job.id}))
        app = Application.objects.get(user=seeker, job=job)
        self.assertEqual(app.status, "Applied")

    def test_duplicate_application_prevention(self):
        _, job, seeker = self._make_employer_and_job("Open")
        Application.objects.create(user=seeker, job=job, status="Applied")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.post(
            reverse("apply_job", kwargs={"job_id": job.id}),
            {"qualification": "B.Tech", "phone": "9876543210", "experience": "2 years"},
        )
        self.assertEqual(Application.objects.filter(user=seeker, job=job).count(), 1)
        self.assertRedirects(response, reverse("job_detail", kwargs={"job_id": job.id}))

    def test_closed_job_application_prevention(self):
        _, job, seeker = self._make_employer_and_job("Closed")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.post(
            reverse("apply_job", kwargs={"job_id": job.id}),
            {"qualification": "B.Tech", "phone": "9876543210", "experience": "2 years"},
        )
        self.assertRedirects(response, reverse("job_detail", kwargs={"job_id": job.id}))
        self.assertEqual(Application.objects.filter(user=seeker, job=job).count(), 0)

    def test_draft_job_application_prevention(self):
        _, job, seeker = self._make_employer_and_job("Draft")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.post(
            reverse("apply_job", kwargs={"job_id": job.id}),
            {"qualification": "B.Tech", "phone": "9876543210", "experience": "2 years"},
        )
        self.assertRedirects(response, reverse("job_detail", kwargs={"job_id": job.id}))
        self.assertEqual(Application.objects.filter(user=seeker, job=job).count(), 0)

    def test_candidate_application_listing(self):
        _, job, seeker = self._make_employer_and_job("Open")
        Application.objects.create(user=seeker, job=job, status="Applied")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.get(reverse("my_applications"))
        self.assertEqual(response.status_code, 200)
        apps = list(response.context["applications"])
        self.assertEqual(len(apps), 1)
        self.assertEqual(apps[0].status, "Applied")

    def test_candidate_application_withdrawal(self):
        _, job, seeker = self._make_employer_and_job("Open")
        app = Application.objects.create(user=seeker, job=job, status="Applied")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.post(
            reverse("withdraw_application", kwargs={"app_id": app.id})
        )
        self.assertRedirects(response, reverse("my_applications"))
        app.refresh_from_db()
        self.assertEqual(app.status, "Withdrawn")

    def test_withdrawn_application_cannot_be_reapplied(self):
        _, job, seeker = self._make_employer_and_job("Open")
        Application.objects.create(user=seeker, job=job, status="Withdrawn")
        self.client.login(username="s6_seeker", password="pass12345")
        response = self.client.post(
            reverse("apply_job", kwargs={"job_id": job.id}),
            {"qualification": "B.Tech", "phone": "9876543210", "experience": "2 years"},
        )
        self.assertEqual(Application.objects.filter(user=seeker, job=job).count(), 1)


class Step6EmployerApplicationAccessTests(TestCase):
    def test_employer_application_listing_own_jobs(self):
        from core.services.employer.workspace import WorkspaceService
        eu = User.objects.create_user(username="s6ea", password="pass12345")
        ep = UserProfile.objects.create(
            user=eu, role="employer", company_name="CoA", email_verified=True
        )
        ws = WorkspaceService.auto_create_from_profile(ep)
        job = Job.objects.create(
            employer=ep, workspace=ws, title="JobA", company="CoA",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        seeker = User.objects.create_user(username="s6sa", password="pass12345")
        UserProfile.objects.create(user=seeker, role="jobseeker", email_verified=True)
        Application.objects.create(user=seeker, job=job, status="Applied")
        self.client.login(username="s6ea", password="pass12345")
        response = self.client.get(reverse("employer_applications"))
        self.assertEqual(response.status_code, 200)
        apps = list(response.context["applications"])
        self.assertEqual(len(apps), 1)

    def test_employer_cannot_access_other_employer_application(self):
        from core.services.employer.workspace import WorkspaceService
        eu1 = User.objects.create_user(username="s6eb1", password="pass12345")
        ep1 = UserProfile.objects.create(
            user=eu1, role="employer", company_name="CoB1", email_verified=True
        )
        eu2 = User.objects.create_user(username="s6eb2", password="pass12345")
        ep2 = UserProfile.objects.create(
            user=eu2, role="employer", company_name="CoB2", email_verified=True
        )
        ws1 = WorkspaceService.auto_create_from_profile(ep1)
        job1 = Job.objects.create(
            employer=ep1, workspace=ws1, title="JobB1", company="CoB1",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        ws2 = WorkspaceService.auto_create_from_profile(ep2)
        job2 = Job.objects.create(
            employer=ep2, workspace=ws2, title="JobB2", company="CoB2",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        seeker = User.objects.create_user(username="s6sb", password="pass12345")
        UserProfile.objects.create(user=seeker, role="jobseeker", email_verified=True)
        app_other = Application.objects.create(user=seeker, job=job2, status="Applied")
        self.client.login(username="s6eb1", password="pass12345")
        response = self.client.get(
            reverse("employer_candidate_detail", kwargs={"app_id": app_other.id})
        )
                # @employer_required redirects non-employers (302), not 404
        self.assertEqual(response.status_code, 404)


class Step6PipelineTransitionTests(TestCase):
    def _make_app(self):
        from core.services.employer.workspace import WorkspaceService
        eu = User.objects.create_user(username="s6pc", password="pass12345")
        ep = UserProfile.objects.create(
            user=eu, role="employer", company_name="CoC", email_verified=True
        )
        ws = WorkspaceService.auto_create_from_profile(ep)
        job = Job.objects.create(
            employer=ep, workspace=ws, title="JobC", company="CoC",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        seeker = User.objects.create_user(username="s6sc", password="pass12345")
        UserProfile.objects.create(user=seeker, role="jobseeker", email_verified=True)
        app = Application.objects.create(user=seeker, job=job, status="Applied")
        return app, eu

    def test_valid_transition_applied_to_screening(self):
        from core.hiring.pipeline import PipelineService
        app, eu = self._make_app()
        PipelineService.transition(app, "Screening", updated_by=eu)
        app.refresh_from_db()
        self.assertEqual(app.status, "Screening")
        self.assertTrue(app.status_history.exists())

    def test_invalid_transition_applied_to_hired_raises(self):
        from core.hiring.pipeline import PipelineService
        from django.core.exceptions import ValidationError
        app, eu = self._make_app()
        with self.assertRaises(ValidationError):
            PipelineService.transition(app, "Hired", updated_by=eu)

    def test_terminal_withdrawn_cannot_move_to_active(self):
        from core.hiring.pipeline import PipelineService
        app, eu = self._make_app()
        PipelineService.transition(app, "Withdrawn", updated_by=eu)
        app.refresh_from_db()
        self.assertEqual(app.status, "Withdrawn")
        with self.assertRaises(Exception):
            PipelineService.transition(app, "Screening", updated_by=eu)

    def test_full_pipeline_to_hired(self):
        from core.hiring.pipeline import PipelineService
        app, eu = self._make_app()
        PipelineService.transition(app, "Screening", updated_by=eu)
        PipelineService.transition(app, "Technical Round", updated_by=eu)
        PipelineService.transition(app, "HR Round", updated_by=eu)
        PipelineService.transition(app, "Final Review", updated_by=eu)
        PipelineService.transition(app, "Offer Sent", updated_by=eu)
        PipelineService.transition(app, "Hired", updated_by=eu)
        app.refresh_from_db()
        self.assertEqual(app.status, "Hired")
        # 6 transitions = 6 history entries
        self.assertEqual(app.status_history.count(), 6)

    def test_status_history_recorded(self):
        from core.hiring.pipeline import PipelineService
        app, eu = self._make_app()
        PipelineService.transition(app, "Rejected", updated_by=eu, notes="Not a fit")
        history = app.status_history.order_by("-updated_at").first()
        self.assertEqual(history.old_status, "Applied")
        self.assertEqual(history.new_status, "Rejected")
        self.assertEqual(history.notes, "Not a fit")
        self.assertEqual(history.updated_by, eu)


class Step6UnauthorizedStatusUpdateTests(TestCase):
    def _make_app(self):
        from core.services.employer.workspace import WorkspaceService
        eu = User.objects.create_user(username="s6ua", password="pass12345")
        ep = UserProfile.objects.create(
            user=eu, role="employer", company_name="CoD", email_verified=True
        )
        ws = WorkspaceService.auto_create_from_profile(ep)
        job = Job.objects.create(
            employer=ep, workspace=ws, title="JobD", company="CoD",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        seeker = User.objects.create_user(username="s6sa2", password="pass12345")
        UserProfile.objects.create(user=seeker, role="jobseeker", email_verified=True)
        app = Application.objects.create(user=seeker, job=job, status="Applied")
        return app, eu, seeker

    def test_seeker_cannot_update_status_via_employer_view(self):
        app, eu, seeker = self._make_app()
        self.client.login(username="s6sa2", password="pass12345")
        response = self.client.post(
            reverse("employer_candidate_detail", kwargs={"app_id": app.id}),
            {"action": "status", "status": "Rejected"},
        )
                # @employer_required redirects non-employers (302), not 302
        self.assertEqual(response.status_code, 302)

    def test_other_employer_cannot_update_status(self):
        app, eu, seeker = self._make_app()
        from core.services.employer.workspace import WorkspaceService
        eu2 = User.objects.create_user(username="s6ua2", password="pass12345")
        ep2 = UserProfile.objects.create(
            user=eu2, role="employer", company_name="CoE", email_verified=True
        )
        ws2 = WorkspaceService.auto_create_from_profile(ep2)
        job2 = Job.objects.create(
            employer=ep2, workspace=ws2, title="JobE", company="CoE",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        self.client.login(username="s6ua2", password="pass12345")
        response = self.client.post(
            reverse("employer_candidate_detail", kwargs={"app_id": app.id}),
            {"action": "status", "status": "Rejected"},
        )
                # @employer_required redirects non-employers (302), not 404
        self.assertEqual(response.status_code, 404)


class Step6ApplicationPersistenceTests(TestCase):
    def _make_app(self):
        from core.services.employer.workspace import WorkspaceService
        eu = User.objects.create_user(username="s6pp", password="pass12345")
        ep = UserProfile.objects.create(
            user=eu, role="employer", company_name="CoF", email_verified=True
        )
        ws = WorkspaceService.auto_create_from_profile(ep)
        job = Job.objects.create(
            employer=ep, workspace=ws, title="JobF", company="CoF",
            description="desc", location="Remote", category="Engineering",
            status="Open",
        )
        seeker = User.objects.create_user(username="s6sp", password="pass12345")
        UserProfile.objects.create(user=seeker, role="jobseeker", email_verified=True)
        app = Application.objects.create(user=seeker, job=job, status="Applied")
        return app, eu, seeker

    def test_status_persists_after_employer_transition(self):
        from core.hiring.pipeline import PipelineService
        app, eu, seeker = self._make_app()
        PipelineService.transition(app, "Screening", updated_by=eu)
        app.refresh_from_db()
        self.assertEqual(app.status, "Screening")

    def test_candidate_sees_updated_status(self):
        from core.hiring.pipeline import PipelineService
        app, eu, seeker = self._make_app()
        PipelineService.transition(app, "Screening", updated_by=eu)
        self.client.login(username="s6sp", password="pass12345")
        response = self.client.get(reverse("my_applications"))
        apps = list(response.context["applications"])
        self.assertEqual(apps[0].status, "Screening")

