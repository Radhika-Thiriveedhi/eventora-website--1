from datetime import datetime, timedelta
from app.utils.helpers import (
    generate_booking_ref,
    generate_invitation_code,
    slugify,
    format_currency,
    time_ago,
)


def test_reference_and_currency_helpers():
    ref = generate_booking_ref()
    inv = generate_invitation_code()
    assert ref.startswith('EVT-') and len(ref) == 12
    assert inv.startswith('INV-') and len(inv) == 12
    assert slugify('Annual Tech Gala 2026!') == 'annual-tech-gala-2026'
    assert format_currency(15000) == '₹15,000'
    assert format_currency(None) == '₹0'
