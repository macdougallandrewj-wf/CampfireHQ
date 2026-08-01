# Campfire MVP Architecture

## Recommended deployment stack
- Web: Next.js, TypeScript, Tailwind CSS, PWA.
- Hosting: Vercel.
- Database and authentication: Supabase Postgres and magic-link authentication.
- Background work: durable jobs backed by Postgres or a managed queue.
- Email intake: inbound email webhook provider added after the first hosted Chapter loop.
- SMS: Twilio or another provider added after manual-message testing validates wording and cadence.
- AI: structured extraction and reasoning behind an adapter; core workflows must function without it.
- Calendar: ICS feed first; direct calendar integrations later.

## Core domains
- Identity: organizations, communities, groups, people, families, memberships, roles, contact identities.
- Chapters: lifecycle, dates, location, readiness, packing, attendance, reviews, memory.
- Signals: append-only business-event history.
- Communication: inbound message, outbound message, thread, delivery, reminder.
- Availability: recurring patterns and event-specific exceptions.
- Metrics: Hours Returned, Leader Load, participation, response rate, Community Momentum.
- Knowledge: official source facts, group decisions, traditions, lessons, and external album links.

## Identity resolution
For an inbound message:
1. Match sender email or phone to a contact identity.
2. Resolve memberships.
3. Use thread metadata or destination alias when available.
4. Use active Chapter and recent conversation context.
5. Apply confidence thresholds.
6. Never expose information from another group.

## Signal pattern
Persist append-only Signals such as:
- `community.created`
- `group.created`
- `membership.added`
- `chapter.created`
- `chapter.interest_requested`
- `rsvp.updated`
- `chapter.confirmed`
- `reminder.due`
- `reminder.sent`
- `chapter.completed`
- `review.received`
- `memory.created`
- `question.received`
- `question.answered`
- `leader.escalation_requested`

The database stores current state for efficient queries. Signals provide audit history and drive side effects. Do not implement full event sourcing unless needed.

## Offline behavior
- Cache Around the Campfire, roster, next Chapter, packing list, and attendance state.
- Queue member RSVP updates locally and sync on reconnect.
- Show the last successful sync time.
- Resolve conflicting RSVP updates using server timestamps while preserving audit Signals.
- Never claim a queued action was delivered until confirmed by the server.

## Security
- Row-level security by group membership.
- Server-side authorization for every mutation.
- Signed, short-lived magic links.
- Encrypt provider secrets.
- Minimize child data.
- Log administrative changes.
- Do not put real personal data in seed fixtures or tests.
