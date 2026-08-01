# Agent Guide for Campfire

Read these files before making changes:
- `.github/copilot-instructions.md`
- `docs/PRODUCT.md`
- `docs/DECISIONS.md`
- `docs/ARCHITECTURE.md`

## Work method
1. Restate the acceptance criteria in the pull request.
2. Inspect existing code and tests before changing architecture.
3. Implement the smallest complete vertical slice.
4. Add or update automated tests.
5. Run formatting, linting, type checks, and tests.
6. Update documentation when behavior or setup changes.
7. Do not silently broaden scope.
8. If a product decision is missing, choose the option that minimizes leader work and user configuration. Record the assumption in the PR.

## Definition of done
- Acceptance criteria are met.
- Tests pass.
- Mobile layout works at 320px width.
- Permissions are enforced server-side.
- Empty, loading, error, and offline states are handled.
- No secrets or personal contact information are committed.
- The change measures or records its effect on Hours Returned, Leader Load, participation, or communication handling when applicable.
