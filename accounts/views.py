from django.contrib import messages
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, TemplateView

from accounts.forms import LoginForm
from accounts.mixins import HRStaffRequiredMixin
from accounts.models import User
from accounts.services import send_verification_email, verify_email_token
from tenancy.mixins import TenantRequiredMixin, TenantUserRequiredMixin
from tenancy.scoping import get_scope


class LoginPageView(TenantRequiredMixin, LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs


class LogoutPageView(LogoutView):
    next_page = reverse_lazy("accounts:login")


class UserListView(HRStaffRequiredMixin, TenantUserRequiredMixin, ListView):
    model = User
    template_name = "accounts/user_list.html"
    context_object_name = "users"
    paginate_by = 20

    def get_queryset(self):
        return get_scope(self.request).users()


class TenantPasswordResetView(PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/emails/password_reset.txt"
    subject_template_name = "accounts/emails/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")


class TenantPasswordResetDoneView(PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class TenantPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")


class TenantPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"


class VerificationPendingView(TenantUserRequiredMixin, TemplateView):
    template_name = "accounts/verification_pending.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.email_verified:
            return redirect("reports:dashboard")
        return super().dispatch(request, *args, **kwargs)


class VerifyEmailView(TenantRequiredMixin, View):
    def get(self, request, token):
        user = verify_email_token(token)
        if user is None:
            messages.error(request, "This verification link is invalid or has expired.")
            return redirect("accounts:login")

        if user.company_id != request.tenant.id:
            messages.error(request, "This verification link is not valid for this organization.")
            return redirect("accounts:login")

        messages.success(request, "Your email has been verified. You can now sign in.")
        return redirect("accounts:login")


class ResendVerificationView(TenantUserRequiredMixin, View):
    def post(self, request):
        if request.user.email_verified:
            return redirect("reports:dashboard")

        send_verification_email(request.user)
        messages.success(request, "A new verification email has been sent.")
        return redirect("accounts:verification_pending")
