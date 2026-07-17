---
hide:
  - navigation
  - toc
---

# NexusHR

**Modern HR management for multi-tenant teams**

NexusHR is an open-source HR SaaS framework built with Django 5. Each customer gets an isolated subdomain workspace with leave management, attendance, recruitment, performance reviews, payroll, expenses, and more.

<div class="grid cards" markdown>

-   :material-domain:{ .lg .middle } __Multi-tenant by design__

    ---

    Subdomain isolation with role-based access controls for every organization workspace.

    [:octicons-arrow-right-24: Architecture](architecture.md)

-   :material-briefcase-outline:{ .lg .middle } __Full HR suite__

    ---

    Employees, org structure, leave, attendance, ATS, performance, expenses, and payroll.

    [:octicons-arrow-right-24: User roles](user-roles.md)

-   :material-rocket-launch-outline:{ .lg .middle } __Self-serve SaaS__

    ---

    Marketing site, Stripe billing, subscription plans, and tenant signup out of the box.

    [:octicons-arrow-right-24: Getting started](getting-started.md)

-   :material-cloud-outline:{ .lg .middle } __Production ready__

    ---

    Docker, PostgreSQL, Gunicorn, and AWS deployment via SST (ECS, RDS, ALB, SES).

    [:octicons-arrow-right-24: AWS deployment](sst-deployment.md)

</div>

## Quick start

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_plans
python manage.py seed_demo
python manage.py runserver
```

| URL | Purpose |
|-----|---------|
| `http://localhost:8000/` | Marketing site |
| `http://demo.localhost:8000/` | Demo tenant app |
| `http://localhost:8000/signup/` | Create a new workspace |

## Tech stack

| Layer | Technology |
|-------|------------|
| Backend | Django 5, Gunicorn |
| Frontend | HTMX, Alpine.js, Pico CSS |
| Database | SQLite (dev), PostgreSQL (prod) |
| Billing | Stripe subscriptions |
| Infra | Docker, SST on AWS |

[Get started :octicons-arrow-right-24:](getting-started.md){ .md-button .md-button--primary }
[View on GitHub :octicons-mark-github-16:](https://github.com/kurtisrogers/NexusHR){ .md-button }
