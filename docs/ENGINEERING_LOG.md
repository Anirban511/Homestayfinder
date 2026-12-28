# Engineering log

What was broken, what changed, why, and what each choice costs. Changes are in
[pull request #1](https://github.com/Anirban511/Homestayfinder/pull/1); the
starting point is commit `3cb65b0`.

## Deployment

| What was breaking | Cause | Change | Tradeoff |
|---|---|---|---|
| Render Blueprint not picked up | `render.yaml` sat in `homestay-fastapi/backend/`; Render looks at the repo root by default | Moved to the root with `rootDir` | One infra file lives outside the app folder |
| Blueprint needed a paid service | Render cron jobs have no free plan | Removed the cron service; optional GitHub Actions ping instead | GitHub's scheduler can run late, so the API may still sleep now and then |
| Web service plan not stated | An omitted `plan` is not the free one | `plan: free` | Sleeps when idle |
| Dependency install fails on new Python | `psycopg2-binary 2.9.9` has no build for 3.13+ | Pinned `PYTHON_VERSION=3.11.9` | Stays on an older Python until the pins are upgraded |
| Setup steps failed after cloning | `.env.example` files were never uploaded | Added them | None |
| `.env` had no effect | Nothing loaded it | `python-dotenv` in `config.py`; real environment variables still win | One more dependency |
| `runall.sh` failed on Windows and was not executable | Looked only for `bin/activate`; file mode 644 | Also checks `Scripts/`; mode 755; LF endings enforced | None |
| Container ignored the platform's port; secrets could be copied into the image | Port hardcoded, no `.dockerignore` | Uses `$PORT`; added `.dockerignore` | None |

## Running the API on Vercel

Render sign-up was blocked, so the API also has to run as a Vercel function.

| Risk | Change | Tradeoff |
|---|---|---|
| SQLite files vanish between requests | Startup fails without PostgreSQL | Needs a hosted database |
| The default signing secret is public | Startup fails without `JWT_SECRET` | One more required setting |
| A connection pool per short-lived copy exhausts the database | `NullPool`; use the provider's pooler | A new connection per request |
| Visitors behind the proxy share an address | Rate limit reads `x-forwarded-for`, which Vercel sets | Counted per copy, so it only slows abuse |
| Default Python may be too new for the pins | `.python-version` set to 3.12 | Upgrade the pins before moving on |

## Correctness and security

| What was breaking | Impact | Change | Tradeoff |
|---|---|---|---|
| `PAYMENT_MODE=real` without a key fell back to the stub | Bookings confirmed with no charge | Startup fails; unknown modes fail too | A misconfigured deploy is down instead of silently wrong |
| No availability check | The same dates could be sold twice | Only **paid** bookings hold dates; checked at booking, intent and confirm, with a row lock on the listing | Unpaid requests can overlap, and the first to pay wins. Holding dates on request would need expiry logic |
| A booking could be paid repeatedly | Duplicate payments and notifications | 409 once paid | None |
| Check-out before check-in, too many guests, negative prices | Bad rows in the database | Schema validation | Past check-in dates are still accepted |
| Dates arrived with time zones, columns have none | Ambiguous comparisons | Converted to naive UTC on input | Assumes dates are calendar days in UTC |
| Message to a missing user or listing | Orphan rows on SQLite, server error on Postgres | 404 | None |
| Rate limit keyed on the proxy's address | Likely one shared limit for all visitors on Render | Trust forwarded headers in the start command | A caller can spoof the header to dodge the limit. A shared store plus a trusted-proxy list would fix that |
| Dropped database connections | Errors after idle periods | `pool_pre_ping=True` | One tiny extra query per checkout |
| Vulnerable `python-jose` 3.3.0 | Known advisories | 3.4.0 | None |

## Web app

| What was breaking or missing | Change | Tradeoff |
|---|---|---|
| Failed requests left pages loading forever or empty | Loading and error states | None |
| A sleeping or busy API logged users out | Token cleared only on 401 | None |
| Validation errors showed as `[object Object]` | List-shaped errors are joined into text | None |
| No messaging or notification screens | Inbox, conversation, notifications, unread badge, "Message host" | Polling (5 s in a conversation, 30 s for the badge) instead of WebSockets: simple, but delayed and uses rate-limit budget |
| The API could not list conversations or name the other person | `GET /api/messages` and `/api/messages/contacts/{id}` | Names are shown only for hosts and conversation partners, so user ids can't be walked. The inbox loads all of a user's messages; page it when volume grows |
| Critical and high advisories in Next.js 14 | Next.js 16, React 19, recharts 3; audit shows none | Needs Node 20.9+. Tailwind stayed on 3 to limit the change |
| Missing favicon (404 on every visit) | Added `app/icon.svg` | None |

## Tests

| Before | After |
|---|---|
| 8 tests, SQLite only, run by hand | 39 tests, SQLite and PostgreSQL, run in CI |

- Rate-limit counters leaked between tests; once the suite passed 100 requests,
  unrelated tests failed with 429. They are now reset for each test.
- Stripe is faked at the SDK boundary. This checks our logic, not Stripe's behaviour.
- The web app has no automated tests. Its flows were checked by hand-written
  browser scripts that are not part of the repo.

## Live deployment

Both apps run on Vercel: [web](https://homestayfinder-web.vercel.app) and
[API](https://homestayfinder-api.vercel.app/api/health), with a free Neon
PostgreSQL database. Signup, listing, messaging, notifications, booking and the
double-booking refusal were checked in a browser on the live site. The test
accounts were deleted afterwards.

A new database is empty, so every search returned nothing. `seed_demo.py` adds
listings marked "Sample:". The tradeoff: their demo host never answers messages.

## Found by booking on the live site

| What was breaking | Change | Tradeoff |
|---|---|---|
| Dates in the past could be booked | 422, with one day of slack for time zones | A booking for yesterday is still accepted |
| A double click could book twice | Button disabled while working | Guards the page only; the API still accepts two identical unpaid requests |
| Logging in from a listing lost your place | Return to the listing; only listing paths accepted | The chosen dates are not kept |
| "My trips" ran one query per booking | `joinedload` | None |

## Moving to Singapore

| Problem | Change | Tradeoff |
|---|---|---|
| API and database ran in the eastern US, far from users in India | Both Vercel projects set to `sin1`; new Neon database in Singapore, data copied across and row counts compared | Slower for visitors in the Americas. The old database is kept, disconnected, as a fallback |

## Not yet verified

A Render deployment, and calls to Stripe's test servers.

## Still to do

1. Stripe Elements and a webhook, with refunds if a paid booking loses its dates.
2. Alembic migrations.
3. Login token in an HttpOnly cookie instead of `localStorage`.
4. Limit the `*.vercel.app` CORS pattern to this project's previews.
5. Frontend tests in CI.
