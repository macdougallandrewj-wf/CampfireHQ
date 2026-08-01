# Campfire Pilot v0.3 — Hosted Ready

A working, mobile-friendly Campfire pilot that can run locally or online.

## Included
- Around the Campfire
- Scarlett and Savannah groups
- Scarlett's roster
- 2026–2027 kickoff Chapter
- August Y Guides newsletter Signals
- RSVP tracking
- Automatic confirmation at three committed families
- Countdown and readiness
- Packing list and agenda
- Chapter lifecycle
- After Action Review
- Leader Load and Hours Returned estimates
- SQLite locally
- PostgreSQL when `DATABASE_URL` is configured
- Docker and Render deployment files

## Local use
Install Python 3.12+, then:

`python -m pip install -r requirements.txt`

`python -m app.seed`

`uvicorn app.main:app --reload`

Open `http://127.0.0.1:8000`.

## Online deployment
Follow `DEPLOY.md`.

## Next vertical slice
Add magic-link authentication and server-side member permissions before inviting the group.
