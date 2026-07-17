# Architecture

NexusHR is a multi-tenant HR SaaS where each customer organization runs on its own subdomain.

## High-level overview

```mermaid
flowchart TB
  subgraph public [Public site — apex domain]
    Landing[Landing page]
    Pricing[Pricing]
    Signup[Self-serve signup]
  end

  subgraph tenant [Tenant app — subdomain]
    Auth[Accounts & auth]
    HR[HR modules]
    Billing[Billing & entitlements]
  end

  subgraph data [Data layer]
    PG[(PostgreSQL)]
    S3[(S3 media)]
  end

  Landing --> Signup
  Signup --> tenant
  Auth --> HR
  HR --> PG
  Billing --> PG
  HR --> S3
```

## Multi-tenancy

| Concept | Implementation |
|---------|----------------|
| Tenant identity | `organization.Company` model with unique `subdomain` |
| Routing | `tenancy.middleware.TenantMiddleware` resolves subdomain from `Host` header |
| Public site | Apex domain (`localhost` / `nexushr.com`) serves marketing app |
| Data isolation | `tenancy.scoping.get_scope()` filters querysets by `company` |
| URLs | `tenancy.utils.tenant_absolute_url()` builds tenant links |

Reserved subdomains (`www`, `api`, `admin`, etc.) cannot be used for tenants.

## Django apps

| App | Responsibility |
|-----|----------------|
| `tenancy` | Subdomain middleware, tenant scoping, mixins |
| `marketing` | Landing, pricing, signup, legal pages |
| `accounts` | User model, roles, auth, email verification |
| `billing` | Plans, subscriptions, Stripe, entitlements |
| `organization` | Company, departments, locations, job titles |
| `employees` | Employee profiles, documents |
| `leave` | Leave types, balances, requests, approvals |
| `attendance` | Clock in/out, timesheets |
| `recruitment` | Job postings, applicants, pipeline |
| `performance` | Goals, review cycles |
| `payroll` | Compensation, payslips |
| `expenses` | Expense claims and approvals |
| `announcements` | Company communications and policies |
| `reports` | Dashboard and analytics |

## Subscription entitlements

Plans (Starter, Pro, Enterprise) gate module access via `billing.entitlements`. Views use `FeatureRequiredMixin` to redirect users when a module is not included in their plan.

## Authentication flow

1. Users sign in on their tenant subdomain (`acme.localhost`).
2. `LoginForm` validates credentials belong to the current tenant.
3. New signups receive an email verification link before accessing HR modules.
4. Password reset uses Django's built-in token flow with tenant-scoped templates.

## Frontend stack

Server-rendered Django templates with:

- **HTMX** — partial page updates (leave approvals, clock status, recruitment pipeline)
- **Alpine.js** — sidebar and lightweight interactivity
- **Pico CSS** — semantic, classless styling

No separate SPA build step is required.
