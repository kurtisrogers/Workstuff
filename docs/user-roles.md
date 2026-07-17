# User Roles

NexusHR uses role-based access control within each tenant workspace.

## Roles

| Role | Code | Access |
|------|------|--------|
| Super Admin | `super_admin` | Full system access, billing, Django admin |
| HR Admin | `hr_admin` | All HR modules, employee management, announcements |
| HR Manager | `hr_manager` | HR operations and approvals |
| Department Manager | `manager` | Team leave/expense approvals, direct reports |
| Recruiter | `recruiter` | Job postings, applicants, recruitment pipeline |
| Employee | `employee` | Self-service: profile, leave, attendance, payslips, expenses |

## Permission helpers

The `User` model exposes convenience properties:

| Property | Roles included |
|----------|----------------|
| `is_hr_staff` | Super Admin, HR Admin, HR Manager |
| `is_manager_or_above` | Super Admin, HR Admin, HR Manager, Department Manager |
| `can_recruit` | Super Admin, HR Admin, HR Manager, Recruiter |

## View mixins

| Mixin | Purpose |
|-------|---------|
| `TenantRequiredMixin` | Ensures request is on a tenant subdomain |
| `TenantUserRequiredMixin` | Requires login and matching tenant membership |
| `HRStaffRequiredMixin` | Restricts to HR staff roles |
| `FeatureRequiredMixin` | Checks subscription plan entitlements |
| `EmailVerifiedRequiredMixin` | Blocks unverified users from app routes |

## Employee visibility

Managers see only their direct reports (and themselves). HR staff see all employees in the tenant. Employees see their own profile.

## Creating users

| Method | Verification |
|--------|--------------|
| Self-serve signup | Admin user created during workspace signup; verification email sent |
| HR creates employee | New user account created with temporary password; verification email sent |
