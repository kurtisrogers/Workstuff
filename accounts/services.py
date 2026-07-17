from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse

from accounts.models import EmailVerificationToken, User
from tenancy.utils import tenant_absolute_url


def build_verification_url(user: User, token: str) -> str:
    if not user.company:
        raise ValueError("User must belong to a company for email verification.")
    verify_path = reverse("accounts:verify_email", kwargs={"token": token})
    return tenant_absolute_url(user.company.subdomain, verify_path)


def send_verification_email(user: User) -> EmailVerificationToken:
    token = EmailVerificationToken.create_for_user(user)
    verify_url = build_verification_url(user, token.token)
    context = {
        "user": user,
        "verify_url": verify_url,
        "expiry_hours": EmailVerificationToken.TOKEN_EXPIRY_HOURS,
    }
    subject = render_to_string("accounts/emails/verify_email_subject.txt", context).strip()
    message = render_to_string("accounts/emails/verify_email.txt", context)
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )
    return token


def verify_email_token(token_value: str) -> User | None:
    try:
        token = EmailVerificationToken.objects.select_related("user", "user__company").get(
            token=token_value
        )
    except EmailVerificationToken.DoesNotExist:
        return None

    if not token.is_valid():
        return None

    user = token.user
    token.mark_used()
    if not user.email_verified:
        user.email_verified = True
        user.save(update_fields=["email_verified"])
    return user
