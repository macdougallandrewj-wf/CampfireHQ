# [Slice] Hosted Around the Campfire with magic-link access

## Leader work removed or improved
Allows the leader and members to use the working pilot from their phones without running software locally, while preventing members from changing other families or group settings.

## User story
As a volunteer leader, I want a private hosted group hub so families can view the next Chapter and manage their own RSVPs without contacting me.

## Acceptance criteria
- Deploy a mobile-first web app to a hosted preview environment.
- Leader can request a magic link and access the leader view.
- A member can request a magic link and access only groups where that person has an active membership.
- Around the Campfire shows the next Chapter, countdown, readiness, RSVP summary, packing list, and recent Signals.
- A member can update only their own family's RSVP.
- Leader can create and edit a Chapter.
- Chapter becomes confirmed when at least three families have committed.
- App works at 320px viewport width.
- Relevant pages remain readable offline after one successful visit.
- Queued offline RSVP changes visibly show as pending and synchronize after reconnecting.
- No real personal data is committed in the repository.
- Automated tests cover role restrictions and the three-family confirmation rule.

## Measurement
Record:
- RSVPs updated without leader involvement.
- Questions avoided.
- Estimated minutes returned.
- Leader messages versus Campfire-handled actions.

## Out of scope
- Real SMS.
- Inbound email parsing.
- Stored photos.
- Payments.
- Native mobile apps.
- Yearbooks and generated books.
