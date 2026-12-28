# HomestayFinder

[![CI](https://github.com/Anirban511/Homestayfinder/actions/workflows/ci.yml/badge.svg)](https://github.com/Anirban511/Homestayfinder/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A full-stack homestay booking platform: search stays, list your own, book and
pay, and track the marketplace from an admin dashboard.

**Stack:** FastAPI, SQLAlchemy, Next.js 16, React 19, TypeScript, Tailwind CSS.
SQLite locally, PostgreSQL in production. No API keys are needed to run it.

**Live demo:** https://homestayfinder-web.vercel.app (payments are simulated, so
nothing is charged). [API docs](https://homestayfinder-api.vercel.app/docs).

## Quick start

You need **Python 3.11 or 3.12** and **Node.js 20.9 or newer**.

```bash
git clone https://github.com/Anirban511/Homestayfinder.git
cd Homestayfinder/homestay-fastapi
./runall.sh          # on Windows, run this in Git Bash
```

| What | Where |
|------|-------|
| Web app | http://localhost:3000 |
| API | http://localhost:8000 |
| Interactive API docs | http://localhost:8000/docs |

### Try it

1. Open the web app and **Sign up**.
2. Go to **Browse**, choose **+ Add a listing** and create one.
3. Open the listing, pick dates and press **Book & pay**. Payments are simulated.
4. See the booking under **My trips**.
5. To see **Analytics**, make yourself an admin and reload the page:

```bash
cd backend
source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate
python make_admin.py you@example.com
```

To fill an empty site with sample listings, run `python seed_demo.py` in `backend/`.

### Run the two services by hand

```bash
# Terminal 1: API
cd homestay-fastapi/backend
python -m venv .venv
source .venv/bin/activate        # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload

# Terminal 2: web
cd homestay-fastapi/frontend
npm install
cp .env.example .env.local
npm run dev
```

## Features

| Feature | API | Web app |
|---------|:---:|:-------:|
| Sign up and login (JWT, bcrypt) | ✅ | ✅ |
| Listings and search by keyword and price | ✅ | ✅ |
| Booking with date, capacity and double-booking checks | ✅ | ✅ |
| Payments (simulated, or Stripe on the server side) | ✅ | simulated only |
| Admin analytics | ✅ | ✅ |
| Notifications with unread badge | ✅ | ✅ |
| Host and guest messaging | ✅ | ✅ |

## Tests

```bash
cd homestay-fastapi/backend
pytest
```

The 39 tests cover auth, listings, search, booking rules, payments (including
the Stripe code path with the Stripe API faked), messaging, notifications,
admin access, rate limiting and configuration. CI runs them on SQLite and
PostgreSQL, and typechecks and builds the frontend.

To run them against your own PostgreSQL, set `TEST_DATABASE_URL`. Use a
throwaway database: the tests drop its tables.

## Deployment

The web app runs on [Vercel](https://vercel.com). The API runs either on Vercel
or on [Render](https://render.com).

### All on Vercel (no payment card needed)

Create two projects from this repo, plus a hosted PostgreSQL database such as
[Neon](https://neon.tech) or [Supabase](https://supabase.com).

| Project | Root Directory | Environment variables |
|---------|----------------|-----------------------|
| API | `homestay-fastapi/backend` | `DATABASE_URL` (the pooled connection string), `JWT_SECRET` (a long random string), `CLIENT_URLS` (the web app's URL), `PAYMENT_MODE=stub` |
| Web app | `homestay-fastapi/frontend` | `NEXT_PUBLIC_API_URL` (the API's URL) |

The API refuses to start on Vercel without a real `JWT_SECRET` and a PostgreSQL
`DATABASE_URL`. Variables apply to new deployments, so redeploy after changing one.
The rate limit is counted per running copy of the API.

### API on Render instead

#### 1. Create the service

1. In Render, choose **New > Blueprint** and select your copy of this repo.
   Render reads [`render.yaml`](render.yaml) and creates the web service and a
   PostgreSQL database.
2. When asked for `CLIENT_URLS`, enter your Vercel URL. If you don't have it
   yet, enter `http://localhost:3000` and change it after step 2.
3. Check that `https://<your-service>.onrender.com/api/health` returns
   `"status":"ok"`.

#### 2. Point the web app at it

1. Choose **Add New > Project** and import the repo.
2. Set **Root Directory** to `homestay-fastapi/frontend`.
3. Add the environment variable `NEXT_PUBLIC_API_URL` with your Render URL,
   without a trailing slash.
4. Deploy, then put the Vercel URL into `CLIENT_URLS` on Render.

### Free tier notes

- The API sleeps after about 15 minutes without traffic, and the next request
  takes up to a minute. To keep it awake, add a GitHub repository variable
  `API_URL` with your Render URL. This turns on the
  [keep-alive workflow](.github/workflows/keepalive.yml).
- Render's free PostgreSQL databases expire 30 days after creation. Upgrade the
  database or move to another provider to keep the data.

### Troubleshooting

| Symptom | Cause and fix |
|---------|---------------|
| Render can't find a blueprint | `render.yaml` must be at the repository root. |
| Build fails installing `psycopg2-binary` or `pydantic-core` | The service is on Python 3.13 or newer. Set `PYTHON_VERSION=3.11.9`. |
| Vercel build finds no Next.js app | Set Root Directory to `homestay-fastapi/frontend`. |
| Browser shows a CORS error | Add the exact web origin to `CLIENT_URLS`, with no trailing slash. |
| Web app calls `localhost:8000` in production | Set `NEXT_PUBLIC_API_URL` and redeploy. It is read at build time. |
| API exits with `requires STRIPE_SECRET_KEY` | Set the key, or use `PAYMENT_MODE=stub`. |

## Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | `sqlite:///./homestay.db` | Database connection |
| `JWT_SECRET` | development placeholder | Signs login tokens. **Set it in production.** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Login lifetime |
| `CLIENT_URLS` | `http://localhost:3000` | Allowed web origins, comma-separated |
| `PAYMENT_MODE` | `stub` | `stub` or `real` |
| `STRIPE_SECRET_KEY` | empty | Required when `PAYMENT_MODE=real` |
| `RATE_LIMIT_REQUESTS` | `100` | Requests per client per window |
| `RATE_LIMIT_WINDOW_SECONDS` | `60` | Window length |
| `NEXT_PUBLIC_API_URL` (web) | `http://localhost:8000` | API address |

## Project layout

```
render.yaml                Render blueprint
.github/workflows/         CI and optional keep-alive
homestay-fastapi/
  runall.sh                Starts both services
  backend/app/             routers/, models/, schemas/, services/
  backend/tests/           pytest suite
  frontend/app/            Next.js pages
  frontend/lib/            API client, auth context, types
```

## Known limitations and roadmap

- Live card payments need Stripe Elements in the web app and a Stripe webhook,
  including refunds for a payment that loses a race for the same dates.
- Vercel preview URLs are allowed by a pattern that matches any `*.vercel.app`
  site. Narrow it in `app/main.py` before handling real user data.
- Tables are created at startup. Add Alembic migrations before changing the schema.
- The rate limiter is in memory, so each server instance counts separately.

What was fixed and the reasoning behind each choice is in the
[engineering log](docs/ENGINEERING_LOG.md).

To study the project step by step, follow the [learning path](docs/LEARNING_PATH.md).

## License

[MIT](LICENSE)
