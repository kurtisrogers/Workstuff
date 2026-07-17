import secrets
from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class UserRole(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    HR_ADMIN = "hr_admin", "HR Admin"
    HR_MANAGER = "hr_manager", "HR Manager"
    MANAGER = "manager", "Department Manager"
    RECRUITER = "recruiter", "Recruiter"
    EMPLOYEE = "employee", "Employee"


class User(AbstractUser):
    company = models.ForeignKey(
        "organization.Company",
        on_delete=models.CASCADE,
        related_name="users",
        null=True,
        blank=True,
    )
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.EMPLOYEE,
    )
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    email_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def display_name(self):
        full = self.get_full_name().strip()
        return full or self.username

    @property
    def is_hr_staff(self):
        return self.role in {
            UserRole.SUPER_ADMIN,
            UserRole.HR_ADMIN,
            UserRole.HR_MANAGER,
        }

    @property
    def is_manager_or_above(self):
        return self.role in {
            UserRole.SUPER_ADMIN,
            UserRole.HR_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.MANAGER,
        }

    @property
    def can_recruit(self):
        return self.role in {
            UserRole.SUPER_ADMIN,
            UserRole.HR_ADMIN,
            UserRole.HR_MANAGER,
            UserRole.RECRUITER,
        }


class EmailVerificationToken(models.Model):
    TOKEN_EXPIRY_HOURS = 48

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="email_verification_tokens",
    )
    token = models.CharField(max_length=64, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    @classmethod
    def create_for_user(cls, user: User) -> "EmailVerificationToken":
        cls.objects.filter(user=user, used_at__isnull=True).update(used_at=timezone.now())
        return cls.objects.create(user=user, token=secrets.token_urlsafe(32))

    def is_valid(self) -> bool:
        if self.used_at is not None:
            return False
        expiry = self.created_at + timedelta(hours=self.TOKEN_EXPIRY_HOURS)
        return timezone.now() < expiry

    def mark_used(self) -> None:
        self.used_at = timezone.now()
        self.save(update_fields=["used_at"])
