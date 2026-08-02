# Campfire Pilot v0.6.4 — Invitation Access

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

## v0.6.4
Creates a fresh leader invitation when deploying against an existing database.

## v0.6.4
Prints the leader invitation token on both fresh and existing databases.


## v0.6.4 Ask Campfire

Adds an authenticated in-app chat that can:

- Answer what is next, when, and where.
- Summarize who is coming, maybe, and still unresponsive.
- Provide the agenda and packing list.
- Give the event countdown.
- Update the signed-in member's RSVP from plain language.
- Record questions handled without involving the leader.

This is deterministic for the pilot and does not yet call an AI model or send SMS.


## v0.6.4

- Fixes the Ask Campfire button binding.
- Adds leader-only Chapter editing.
- Standardizes Chapter dates with a date picker.
- Standardizes Chapter times with a time picker.
- Improves date display on Around the Campfire.


## v0.6.4

Replaces the incomplete frontend script with a clean implementation that:
- Reliably opens Ask Campfire.
- Sends chat questions to `/chat`.
- Supports Chapter creation and editing.
- Uses standardized date and time fields.
- Preserves invitation-cookie authentication.
- Adds a favicon to remove the unrelated 404 warning.


## v0.6.4

- Makes Ask Campfire compact without hiding its basic controls.
- Moves Close to the top-right as a standard × button.
- Keeps quick prompts and the message box visible.
- Moves the flame logo into the header and removes the large standalone logo.
- Prevents attendance questions such as “Who’s coming?” from changing an RSVP.
- Requires explicit first-person language for RSVP changes.


## v0.6.4

- Shrinks the invitation-screen logo.
- Reduces vertical padding on the welcome screen.
- Improves the invitation card layout for mobile devices.
- Keeps the main header logo compact and discreet.
