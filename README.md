# Campfire Pilot v0.4.1 — Secure Group Access

Campfire is a mobile-first coordinator for volunteer-led communities.

## New in v0.4.1
- Supabase email magic-link sign-in.
- Server-side Supabase session validation.
- Users see only groups tied to their roster email.
- Leaders can create and advance Chapters.
- Members can update only their own family's RSVP.
- Members can contribute After Action Reviews.
- Unauthenticated visitors see only the sign-in screen.

## Existing pilot capabilities
- Around the Campfire.
- Scarlett and Savannah groups.
- 2026–2027 kickoff Chapter.
- August newsletter Signals.
- RSVP tracking and automatic confirmation at three families.
- Countdown, readiness, agenda, packing list, Signals, and memories.
- SQLite locally and PostgreSQL online.

## Deployment
Upload this version over the current repository contents, commit, and push.
Render should redeploy automatically.

Then follow `AUTH_SETUP.md`.

## v0.4.1
Fixes the Supabase magic-link redirect loop by explicitly persisting the returned session.
