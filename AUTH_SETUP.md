# Campfire v0.4 Authentication Setup

## 1. Add environment variables in Render

In the Campfire Render Web Service, open **Environment** and add:

- `SUPABASE_URL` = your Supabase project URL
- `SUPABASE_PUBLISHABLE_KEY` = your `sb_publishable_...` key

Save the changes and allow Render to redeploy.

## 2. Configure Supabase redirect URLs

In Supabase, open **Authentication > URL Configuration**.

Set the Site URL to your live Campfire address:

`https://campfirehq.onrender.com`

Add these Redirect URLs:

- `https://campfirehq.onrender.com`
- `https://app.campfirehq.co` after the custom domain is connected
- `http://127.0.0.1:8000` for local testing

## 3. Test Andrew's leader account

Open the live Campfire site and enter:

`macdougall.andrewj@gmail.com`

Click the link in the Supabase email. The site should open Around the Campfire and show both groups.

## 4. Test member permissions

Use one roster email in a private/incognito browser.

A member should:
- See only their group.
- View the roster, Chapter, Signals, and packing information.
- Update only their own RSVP.
- Add an After Action Review.

A member should not:
- Create or advance a Chapter.
- Update another family's RSVP.
- Access another group.

## Important

The publishable key is intended for client-side use. Never add a Supabase secret key or service-role key to the public repository or browser code.
