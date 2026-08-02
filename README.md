# Campfire Pilot v0.5.2 — Invitation Access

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

## v0.5.2
Creates a fresh leader invitation when deploying against an existing database.

## v0.5.2
Prints the leader invitation token on both fresh and existing databases.
