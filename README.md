# Campfire Pilot v0.6.2 — Invitation Access

A hosted, mobile-first Campfire pilot secured without passwords or email authentication.

## Access model
- Leader creates or receives a private one-time invitation.
- Invitation remembers the browser for 60 days.
- Members can see only their own group.
- Members can update only their own family RSVP.
- Leaders can manage Chapters and issue invitations.
- No SMTP, magic links, or Supabase Auth required.

## Deploy
Upload over the current repository, commit, and push.
Then follow `INVITE_ACCESS_SETUP.md`.

## Current capabilities
- Around the Campfire
- Scarlett and Savannah groups
- 2026–2027 kickoff Chapter
- Newsletter Signals
- RSVP tracking
- Automatic confirmation at three committed families
- Countdown, readiness, packing list, and agenda
- After Action Review and memories
- Leader Load and Hours Returned estimates

## v0.6.2
Creates a fresh leader invitation when deploying against an existing database.

## v0.6.2
Prints the leader invitation token on both fresh and existing databases.


## v0.6.2 Ask Campfire

Adds an authenticated in-app chat that can:

- Answer what is next, when, and where.
- Summarize who is coming, maybe, and still unresponsive.
- Provide the agenda and packing list.
- Give the event countdown.
- Update the signed-in member's RSVP from plain language.
- Record questions handled without involving the leader.

This is deterministic for the pilot and does not yet call an AI model or send SMS.


## v0.6.2

- Fixes the Ask Campfire button binding.
- Adds leader-only Chapter editing.
- Standardizes Chapter dates with a date picker.
- Standardizes Chapter times with a time picker.
- Improves date display on Around the Campfire.


## v0.6.2

Replaces the incomplete frontend script with a clean implementation that:
- Reliably opens Ask Campfire.
- Sends chat questions to `/chat`.
- Supports Chapter creation and editing.
- Uses standardized date and time fields.
- Preserves invitation-cookie authentication.
- Adds a favicon to remove the unrelated 404 warning.
