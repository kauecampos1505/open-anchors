# Contributing to Open-Anchors

Thank you for considering a contribution! This project is small and
pragmatic: it aims to be the open, self-hosted AR anchor cloud that
anyone can run. Contributions should make the server, the SDKs or the
docs better for the next person who installs it.

## How to contribute

1. **Check the status table in the README first.** Features marked as
   roadmap are open for design discussion — open an issue before writing
   a large implementation.
2. Fork the repository and create a branch from `main`
   (`git checkout -b feat/my-change`).
3. Keep changes focused: one feature or fix per pull request.
4. Add or update tests for behavior changes
   (`python -m pytest backend/tests -q` must pass).
5. Run the linter and formatter before opening the PR:
   ```bash
   ruff check backend/openanchors backend/tests
   ruff format backend/openanchors backend/tests
   ```
6. Update the docs (README / `docs/ARCHITECTURE.md` / CHANGELOG) when a
   change affects users.
7. Open a pull request describing **what** changed, **why**, and how you
   tested it.

## Code style

- Python 3.10+, type hints on public functions, `ruff` clean.
- Public API responses follow OGC GeoPose shapes — do not invent a
  second pose format.
- Never claim as done what is not: if a feature depends on an external
  service (e.g. HLOC), it must degrade honestly (see `/localize`
  returning 501 when unconfigured).

## Reporting bugs

Open an issue with: what you did, what you expected, what happened
(including the exact request/response or log lines), and your
environment (OS, Python version, Docker or local install).

## Code of Conduct

By participating you agree to follow the
[Code of Conduct](CODE_OF_CONDUCT.md). Be kind, be precise, assume good
faith.
