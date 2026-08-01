# Campfire Copilot Handoff Pack

This pack creates a persistent bridge between Campfire's product decisions and GitHub Copilot.

## Install
Copy the contents into the root of the Campfire repository, preserving hidden folders such as `.github`.

Commit the files to the default branch before assigning work to Copilot.

## Start the first task
1. Create a GitHub issue using `FIRST_ISSUE.md`.
2. Assign the issue to Copilot.
3. Copilot should open a pull request.
4. Review the pull request's screenshots, checks, permission behavior, and scope.
5. Request changes in the pull request comments when needed.

Copilot automatically reads `.github/copilot-instructions.md`. Agent-capable tools can also read `AGENTS.md`.

This arrangement does not create a live connection between ChatGPT and GitHub. It makes the repository itself the shared communication channel, removing the need to repeatedly relay product context.
