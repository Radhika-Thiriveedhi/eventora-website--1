from app.models import VenueBooking


def has_booking_conflict(venue_id, start, end):
    """Return True when an existing confirmed booking overlaps [start, end)."""
    conflict = VenueBooking.query.filter(
        VenueBooking.venue_id == venue_id,
        VenueBooking.status == 'confirmed',
        VenueBooking.start_date < end,
        VenueBooking.end_date > start,
    ).first()
    return conflict is not None


def calculate_booking_total(venue, start, end):
    """Compute total venue rental price based on day count (minimum 1 day)."""
    days = (end - start).days or 1
    return (venue.price_per_day or 0) * days
