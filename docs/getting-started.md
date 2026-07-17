# Getting Started

This guide walks through local development setup for NexusHR.

## Prerequisites

- Python 3.12+
- pip
- (Optional) Docker and Docker Compose for production-like local runs

## Install

```bash
git clone https://github.com/kurtisrogers/NexusHR.git
cd NexusHR
pip install -r requirements.txt
```

## Database setup

```bash
python manage.py migrate
python manage.py seed_plans
python manage.py seed_demo
```

`seed_plans` creates Starter, Pro, and Enterprise subscription tiers. `seed_demo` provisions a demo tenant at `demo.localhost` with sample employees and HR data.

## Run the development server

```bash
python manage.py runserver
```

### URLs

| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | Marketing landing page |
| `http://localhost:8000/pricing/` | Subscription plans |
| `http://localhost:8000/signup/` | Self-serve tenant signup |
| `http://demo.localhost:8000/` | Demo tenant application |

!!! tip "Subdomain routing"
    Tenant subdomains use `*.localhost`, which resolves to `127.0.0.1` on most systems. If subdomains fail locally, add entries to `/etc/hosts` or use a tool like `dnsmasq`.

## Demo accounts

Sign in at `http://demo.localhost:8000/accounts/login/`:

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | Super Admin |
| `hr.admin` | `hr123` | HR Admin |
| `manager` | `mgr123` | Department Manager |
| `employee` | `emp123` | Employee |
| `recruiter` | `rec123` | Recruiter |

## Stripe (optional)

Copy `.env.example` to `.env` and set Stripe keys:

```bash
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

Without Stripe keys, signups activate subscriptions in dev mode automatically.

## Email verification

New signups receive a verification email before full app access. In development, emails print to the console (`EMAIL_BACKEND=console`). Configure SMTP or AWS SES in production — see [AWS Deployment](sst-deployment.md#environment-variables).

## Quality checks

```bash
pip install -r requirements-dev.txt
pre-commit install
python manage.py test
ruff check .
```

## Docker (production-like)

```bash
docker compose up --build
```

Uses PostgreSQL, Gunicorn, and production Django settings.
