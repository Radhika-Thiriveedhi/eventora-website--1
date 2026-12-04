# Changelog

## [1.1.0] - 2026-12-04
### Added
- JSON summary & feed endpoints: `/admin/api/summary`, `/guests/api/event/<eid>/summary`, `/reports/api/summary`, `/organizer/events/api/list`, `/api/events`, `/venues/api/list`, `/vendors/api/list`, `/budget/api/event/<eid>/summary`, and `/health`.
- Expanded pytest coverage for admin sub-consoles, guest CSV import/filters, notifications, reports RBAC, venues/vendors filters, budget tracking, and helper utilities.
- Focus accessibility (`:focus-visible`) and print layout stylesheet rules in `static/css/style.css`.

## [1.0.0] - 2026-12-02
### Added
- Initial release of Eventora featuring 4 role portals, double-booking conflict prevention, budget tracking, guest management, and reporting dashboards.
