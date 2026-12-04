# Eventora JSON API Reference

| Endpoint | Auth Scope | Description |
| --- | --- | --- |
| `GET /health` | Public | Returns service readiness payload (`{'status': 'ok', 'service': 'Eventora'}`) |
| `GET /api/events` | Public | Lists public events with optional `?category=` filter |
| `GET /venues/api/list` | Public | Lists active venues with optional `?city=` filter |
| `GET /vendors/api/list` | Public | Lists verified available vendors with optional `?category=` filter |
| `GET /notifications/count` | Login | Unread notifications count for authenticated user |
| `GET /organizer/events/api/list` | Login | Role-scoped events JSON list |
| `GET /budget/api/event/<eid>/summary` | Organizer / Admin | Event budget, estimated vs. actual totals, and remaining balance |
| `GET /guests/api/event/<eid>/summary` | Organizer / Admin | Confirmed, declined, pending, and total RSVP counts |
| `GET /reports/api/summary` | Organizer / Admin | Event, booking, and paid revenue totals |
| `GET /admin/api/summary` | Admin | Platform-wide KPI counts and revenue total |
