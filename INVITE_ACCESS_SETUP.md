# Campfire v0.5.2 Invite Access

This version removes Supabase authentication. It uses:

- One-time private invitation links
- Secure HTTP-only browser cookies
- 60-day remembered-device sessions
- Group and role permissions enforced by the FastAPI server

## Deploy

1. Replace the repository files with this package.
2. Commit and push:
   `Replace email auth with invitation access`
3. Let Render redeploy.

## Get Andrew's first leader invitation

The seed process prints a line in the Render deployment logs:

`LEADER_INVITE_TOKEN=...`

Copy only the token after the equals sign.

Open:

`https://campfirehq.onrender.com/invite/TOKEN_HERE`

Click **Enter Campfire**.

The invitation is one-time use. The browser will remain signed in for 60 days.

## Create member invitations

After signing in as leader:

1. Open the browser developer console or API docs temporarily.
2. POST to:
   `/groups/1/members/MEMBER_ID/invite`
3. Campfire returns a private `invite_url`.
4. Send that URL to the matching dad.

A leader-facing **Copy invite** button is the next UI improvement.

## Security notes

- Anyone with an unused invitation URL can redeem it, so send links privately.
- Each link expires after 30 days and can be used only once.
- Members can access only their own group.
- Members can update only their own RSVP.
- Leaders can manage Chapters and issue invitations.
- Signing out clears the browser session.


## Existing database fix

Version 0.5.1 generates a fresh leader invitation even when the hosted database was already seeded. After deployment, look for `LEADER_INVITE_TOKEN=...` in the Render logs.


## Fresh database fix

Version 0.5.2 prints a leader invitation for both a newly seeded database and
an existing database. The deployment log will contain:

`LEADER_INVITE_TOKEN=...`
