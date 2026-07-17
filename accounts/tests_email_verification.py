from django.core import mail
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from accounts.models import EmailVerificationToken
from accounts.services import send_verification_email, verify_email_token
from hrms.test_utils import create_company, create_tenant_subscription, create_user

TENANT_HOST = "testco.localhost"


class EmailVerificationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.company = create_company(name="Verify Co", subdomain="testco")
        create_tenant_subscription(self.company)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_send_verification_email(self):
        user = create_user("verifyme", company=self.company, email_verified=False)
        user.email = "verify@example.com"
        user.save(update_fields=["email"])

        token = send_verification_email(user)

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(token.token, mail.outbox[0].body)
        self.assertEqual(mail.outbox[0].to, ["verify@example.com"])
        self.assertTrue(
            EmailVerificationToken.objects.filter(user=user, token=token.token).exists()
        )

    def test_verify_email_token_marks_user_verified(self):
        user = create_user("verifyme", company=self.company, email_verified=False)
        token = EmailVerificationToken.create_for_user(user)

        verified_user = verify_email_token(token.token)

        self.assertIsNotNone(verified_user)
        user.refresh_from_db()
        self.assertTrue(user.email_verified)
        token.refresh_from_db()
        self.assertIsNotNone(token.used_at)

    def test_verify_email_token_rejects_invalid_token(self):
        self.assertIsNone(verify_email_token("not-a-real-token"))

    def test_unverified_user_redirected_from_dashboard(self):
        create_user("unverified", company=self.company, email_verified=False)
        self.client.login(username="unverified", password="testpass123")

        response = self.client.get(reverse("reports:dashboard"), HTTP_HOST=TENANT_HOST)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:verification_pending"))

    def test_verified_user_can_access_dashboard(self):
        create_user("verified", company=self.company, email_verified=True)
        self.client.login(username="verified", password="testpass123")

        response = self.client.get(reverse("reports:dashboard"), HTTP_HOST=TENANT_HOST)

        self.assertEqual(response.status_code, 200)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_verify_email_view(self):
        user = create_user("linkuser", company=self.company, email_verified=False)
        token = EmailVerificationToken.create_for_user(user)

        response = self.client.get(
            reverse("accounts:verify_email", kwargs={"token": token.token}),
            HTTP_HOST=TENANT_HOST,
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("accounts:login"))
        user.refresh_from_db()
        self.assertTrue(user.email_verified)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_resend_verification_email(self):
        user = create_user("resend", company=self.company, email_verified=False)
        user.email = "resend@example.com"
        user.save(update_fields=["email"])
        self.client.login(username="resend", password="testpass123")

        response = self.client.post(
            reverse("accounts:resend_verification"),
            HTTP_HOST=TENANT_HOST,
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(response.url, reverse("accounts:verification_pending"))
