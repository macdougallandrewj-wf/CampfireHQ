# Put Campfire Online

This version can be deployed without rewriting the app.

## 1. Upload to GitHub
1. Open the `CampfireHQ1/campfire` repository.
2. Upload every file and folder from this package.
3. Commit to the default branch.

## 2. Deploy on Render
1. Create a Render account and connect GitHub.
2. Choose **New > Blueprint**.
3. Select `CampfireHQ1/campfire`.
4. Render reads `render.yaml`, creates the web service and PostgreSQL database, and deploys the app.
5. Open the generated Render URL and confirm `/health` returns `{"status":"ok"}`.

## 3. Connect the Campfire subdomain
In Render, open the web service and add the custom domain:

`app.campfirehq.co`

Render will show the DNS record to add at Wix. In Wix:
1. Open Domains > campfirehq.co > Manage DNS records.
2. Add the exact CNAME record Render provides.
3. Return to Render and verify the domain.

## 4. What is live
- Around the Campfire
- Scarlett and Savannah groups
- The 2026–2027 kickoff Chapter
- RSVP tracking
- Three-family automatic confirmation
- Countdown and readiness
- Signals from the August newsletter
- After Action Review
- Leader-load and Hours Returned estimates

## Security limitation
This hosted pilot does not yet have magic-link authentication. Do not share the URL with the full group until authentication is added. Use it privately to verify the deployment first.
