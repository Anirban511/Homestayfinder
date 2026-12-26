# Learning path

Ten steps through the project, in the order a request travels. For each one, read
the files, run the experiment, then answer the questions without looking.
Backend paths are under `homestay-fastapi/backend`, web paths under
`homestay-fastapi/frontend`.

| Done | Step |
|:----:|------|
| [ ] | 1. Run it and map it |
| [ ] | 2. The database models |
| [ ] | 3. A request through FastAPI |
| [ ] | 4. Passwords and tokens |
| [ ] | 5. Booking rules and double booking |
| [ ] | 6. Payments |
| [ ] | 7. Messaging, notifications and admin |
| [ ] | 8. Testing |
| [ ] | 9. The web app |
| [ ] | 10. Deployment and CI |

## 1. Run it and map it
**Read:** [README](../README.md), `../runall.sh`, `app/main.py`.
**Try:** run the app, then open http://localhost:8000/docs and call `/api/health`.
**Answer:** Which process serves port 3000, and which 8000? What are the seven routers?

## 2. The database models
**Read:** `app/database.py`, `app/models/`.
**Try:** draw the six tables and their foreign keys on paper.
**Answer:** Why is `price` stored on a booking when the listing already has one? What does `create_all` not do?

## 3. A request through FastAPI
**Read:** `app/routers/places.py`, `app/schemas/place.py`, `app/deps.py`.
**Try:** send a listing with price `-5` from `/docs` and read the error.
**Answer:** Where is that request rejected, before or inside the route? What does `Depends(get_db)` do?

## 4. Passwords and tokens
**Read:** `app/security.py`, `app/routers/auth.py`, `app/deps.py`.
**Try:** log in, then paste the token into a JWT decoder and read its fields.
**Answer:** Can the holder read the token? Can they change it? Why is the admin role read from the database?

## 5. Booking rules and double booking
**Read:** `app/schemas/booking.py`, `app/routers/bookings.py`, `app/services/availability.py`, `tests/test_booking_rules.py`.
**Try:** book a listing, pay, then book overlapping dates. Then book from the checkout day.
**Answer:** Why the strict `<` and `>` in the overlap query? What happens when two guests hold unpaid requests for the same dates?

## 6. Payments
**Read:** `app/services/payment_service.py`, `app/routers/payments.py`, `tests/test_payment_real.py`.
**Try:** set `PAYMENT_MODE=real` with no key and start the API.
**Answer:** Why must it refuse to start? What is the row lock for? What breaks if the browser closes after paying?

## 7. Messaging, notifications and admin
**Read:** `app/routers/messages.py`, `notifications.py`, `admin.py`, `app/rate_limit.py`.
**Try:** message a host from a second account. Make yourself admin and open Analytics.
**Answer:** Why are contact names limited to hosts and conversation partners? What does polling cost?

## 8. Testing
**Read:** `tests/conftest.py`, then any two test files.
**Try:** break the overlap check, run `pytest`, and see which tests fail. Restore it.
**Answer:** How does each test get an empty database? Why run on both SQLite and PostgreSQL?

## 9. The web app
**Read:** `lib/api.ts`, `lib/auth-context.tsx`, `app/providers.tsx`, `app/listings/[id]/page.tsx`, `app/messages/[id]/page.tsx`.
**Try:** watch the Network tab while you book a stay, and name each request.
**Answer:** Why does only a 401 log you out? Why must pages that use state say `"use client"`?

## 10. Deployment and CI
**Read:** `../../render.yaml`, `Dockerfile`, `app/config.py`, `../../.github/workflows/`, the [engineering log](ENGINEERING_LOG.md).
**Try:** open a pull request with a failing test and watch CI stop it.
**Answer:** Why can't SQLite be used on Vercel? Why is there no connection pool there? What is CORS protecting?
