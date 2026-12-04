# Eventora System Architecture

Eventora follows a modular Flask Application Factory design:

- **Application Factory (`app/__init__.py`)**: Initializes `SQLAlchemy` and `LoginManager`, registers 11 role and domain blueprints, configures custom error pages (`403`, `404`, `500`), and applies HTTP security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
- **Domain Blueprints**:
  - `public` (`/`), `auth` (`/auth`), `admin` (`/admin`)
  - `events` (`/organizer/events`), `venues` (`/venues`), `vendors` (`/vendors`)
  - `bookings` (`/bookings`), `budget` (`/budget`), `guests` (`/guests`)
  - `notifications` (`/notifications`), `reports` (`/reports`)
- **Service Layer (`app/services/`)**: Encapsulates conflict detection and pricing calculations cleanly outside route controllers.
- **Persistence (`app/models.py`)**: 11 relational SQLAlchemy models (`User`, `Event`, `Venue`, `VenueBooking`, `VendorProfile`, `VendorBooking`, `VendorReview`, `Booking`, `Budget`, `Expense`, `Guest`, `Notification`).
