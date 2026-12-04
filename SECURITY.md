# Security Policy

## Supported Version

| Branch | Status |
| --- | --- |
| `main` (v1.2.x) | Active |
| `< v1.0.0` | Unsupported |

## Built-in Security Safeguards

- **Password Storage**: User credentials are salted and hashed with Werkzeug before persistence.
- **Role-Based Access Control**: Protected routes verify user sessions and role decorators (`@admin_required`, `@organizer_required`, `@vendor_required`).
- **Response Headers**: Responses include `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, and `Referrer-Policy` headers alongside `HttpOnly` and `SameSite=Lax` cookies.

## Reporting a Vulnerability

Please report suspected vulnerabilities privately to `radhikathiriveedhi@gmail.com` with steps to reproduce and affected modules.
