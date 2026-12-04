# Changelog

## [1.1.0] - 2026-12-04
### Added
- JSON summary & feed endpoints: `/admin/api/summary`, `/guests/api/event/<eid>/summary`, `/reports/api/summary`, `/organizer/events/api/list`, `/api/events`, `/venues/api/list`, `/vendors/api/list`, `/budget/api/event/<eid>/summary`, and `/health`.
- Expanded pytest coverage for admin sub-consoles, guest CSV import/filters, notifications, reports RBAC, venues/vendors filters, budget tracking, and helper utilities.
- Focus accessibility (`:focus-visible`) and print layout stylesheet rules in `static/css/style.css`.

## [1.0.0] - 2026-12-02
### Added
- Initial release of Eventora featuring 4 role portals, double-booking conflict prevention, budget tracking, guest management, and reporting dashboards.

## [1.2.0] - 2026-12-04
### Added
- GitHub Actions CI pipeline (`.github/workflows/ci.yml`), `pytest.ini`, and expanded `.gitignore`.
- Developer and community policies (`CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`) and manuals (`docs/ARCHITECTURE.md`, `docs/API_REFERENCE.md`, `docs/DEVELOPER_GUIDE.md`).
- Security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), hardened session cookies, and dedicated `403.html` template.
- Automated health diagnostic probe (`scripts/verify_platform.py`) and extracted `app/services/venue_service.py`.
- Full E2E multi-role lifecycle test suite (`tests/test_integration.py`) and security/error handler suite (`tests/test_security_and_errors.py`).
