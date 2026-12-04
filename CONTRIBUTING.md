# Contributing to Eventora

Thank you for helping improve **Eventora** across event management, venue conflict prevention, vendor coordination, guest rosters, and financial tracking.

## Getting Started

1. Set up a local Python 3.11+ environment and install dependencies:
   ```bash
   python -m venv venv
   pip install -r requirements.txt
   ```
2. Run the full automated test suite before opening a pull request:
   ```bash
   python -m pytest -v
   ```
3. Run the automated route & API health probe:
   ```bash
   python scripts/verify_platform.py
   ```

## Pull Request Guidelines

- Branch from `main` using descriptive branch names (`feat/...`, `fix/...`, `refactor/...`, `test/...`, `docs/...`, `ci/...`).
- Use Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `ci:`).
- Ensure every new route, service helper, or model invariant has automated test coverage under `tests/` running cleanly with `create_app('testing')`.
