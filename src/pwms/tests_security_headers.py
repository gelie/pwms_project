"""
Transport-security headers.

The production service sits behind an edge/ADC that terminates TLS. Django only
emits ``Strict-Transport-Security`` when it sees a secure request, so the proxy
contract (``X-Forwarded-Proto: https``) is as important as the setting itself.
These tests pin the application half of that contract: the header is emitted on
secure requests, respects the configured flags, and is absent when disabled.

The proxy half is covered by ``deploy/nginx/pwms.conf.example`` and verified on
the host with the commands in ``deploy/nginx/README.md``.
"""

from django.test import TestCase, override_settings


class HSTSHeaderTests(TestCase):
    """HSTS is emitted by SecurityMiddleware on secure requests only."""

    def test_hsts_is_sent_on_secure_requests(self):
        response = self.client.get("/pwms/login/", secure=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers["Strict-Transport-Security"],
            "max-age=31536000",
        )

    @override_settings(SECURE_HSTS_SECONDS=0)
    def test_hsts_is_absent_when_disabled(self):
        response = self.client.get("/pwms/login/", secure=True)

        self.assertNotIn("Strict-Transport-Security", response.headers)

    @override_settings(SECURE_HSTS_SECONDS=31536000)
    def test_hsts_is_not_sent_on_plain_http(self):
        response = self.client.get("/pwms/login/")

        self.assertNotIn("Strict-Transport-Security", response.headers)

    @override_settings(
        SECURE_HSTS_SECONDS=600,
        SECURE_HSTS_INCLUDE_SUBDOMAINS=True,
        SECURE_HSTS_PRELOAD=True,
    )
    def test_subdomains_and_preload_are_opt_in(self):
        response = self.client.get("/pwms/login/", secure=True)

        self.assertEqual(
            response.headers["Strict-Transport-Security"],
            "max-age=600; includeSubDomains; preload",
        )

    @override_settings(
        SECURE_HSTS_SECONDS=31536000,
        SECURE_HSTS_INCLUDE_SUBDOMAINS=False,
        SECURE_HSTS_PRELOAD=False,
    )
    def test_default_does_not_extend_to_shared_subdomains(self):
        response = self.client.get("/pwms/login/", secure=True)

        header = response.headers["Strict-Transport-Security"]
        self.assertNotIn("includeSubDomains", header)
        self.assertNotIn("preload", header)
