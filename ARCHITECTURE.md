# Campfire MVP Architecture

## Product boundary

The MVP is a modular monolith. That is intentional: one deployable service is faster to test and easier to change than premature microservices.

## Core modules

1. **Identity and permissions**
   - Leader/admin
   - Member/family
   - Agent/service account

2. **Group directory**
   - Separate Scarlett and Savannah groups
   - Family membership and roles
   - Availability and recurring conflicts

3. **Chapter Engine**
   - Draft
   - Gauging interest
   - Confirmed at 3 committed families
   - Planning
   - Ready
   - Completed
   - Archived/cancelled

4. **Communication service**
   - Outbound SMS adapter
   - Inbound SMS webhook
   - Two-reminder-per-week policy
   - Natural-language question answering over group data

5. **Email intake service**
   - Dedicated forwarding address per organization/group
   - Parse official Y Guides emails
   - Classify Scarlett, Savannah, or both
   - Ask Andrew only below 60% confidence

6. **Dashboard**
   - Next Chapter countdown
   - Readiness progress
   - Who is coming
   - What to bring
   - Upcoming chapters
   - Journey/memory timeline

7. **Memory service**
   - After Action Reviews
   - Photos and captions
   - Lessons learned
   - Chapter recap generation
   - Future book export

## Near-term integrations

- Twilio for SMS
- Postmark inbound email for forwarding
- Supabase/Postgres for production database and file storage
- OpenAI API for extraction, classification, summarization, and Q&A
- iCalendar feed for calendar subscriptions

## Engineering principle

Operational reliability comes before storytelling features. The book is generated from data collected by a coordinator that already works well.
