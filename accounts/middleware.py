from django.shortcuts import redirect
from django.urls import Resolver404, resolve


class EmailVerificationMiddleware:
    """Redirect unverified tenant users to the verification pending page."""

    EXEMPT_PREFIXES = (
        "/accounts/verify",
        "/accounts/login",
        "/accounts/logout",
        "/accounts/password-reset",
        "/static/",
        "/media/",
        "/admin/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if self._should_redirect(request):
            return redirect("accounts:verification_pending")
        return self.get_response(request)

    def _should_redirect(self, request) -> bool:
        if request.is_public_site or not request.tenant:
            return False
        if not request.user.is_authenticated:
            return False
        if request.user.email_verified:
            return False
        if request.user.company_id != request.tenant.id:
            return False
        if any(request.path.startswith(prefix) for prefix in self.EXEMPT_PREFIXES):
            return False
        try:
            match = resolve(request.path)
        except Resolver404:
            return True
        return match.url_name not in {
            "verify_email",
            "resend_verification",
            "verification_pending",
        }
