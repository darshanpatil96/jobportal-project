"""
Regression test for legacy /login/ URL redirect.
Ensures that the legacy route permanently redirects to the canonical /accounts/login/ route.
"""

from django.test import TestCase, Client


class LoginRedirectTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_login_url_redirect(self):
        """GET /login/ should issue a 301 redirect to /accounts/login/."""
        response = self.client.get('/login/', follow=False)
        # Expect permanent redirect (301)
        self.assertEqual(response.status_code, 301)
        # Location header may be absolute or relative; Django's RedirectView yields absolute path
        self.assertIn('/accounts/login/', response['Location'])
