# Magic-link loop fix

Version 0.4.1 explicitly consumes the session returned in the Supabase
magic-link URL before rendering the sign-in screen.

## Deploy

1. Replace the current repository files with this package.
2. Commit and push.
3. Let Render redeploy.
4. In Supabase Authentication > URL Configuration, confirm:
   - Site URL: `https://campfirehq.onrender.com`
   - Redirect URL: `https://campfirehq.onrender.com/**`
   - Add `https://app.campfirehq.co/**` when the custom domain is active.
5. Request a fresh magic link. Old links are single-use.

## Mobile note

Open the link in the same browser where you requested it whenever possible.
Some email apps open links inside an isolated in-app browser. If that still
prevents sign-in, use "Open in browser" from the email app's menu.
