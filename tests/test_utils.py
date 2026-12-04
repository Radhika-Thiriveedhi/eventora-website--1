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


def test_time_ago_formatting():
    now = datetime.utcnow()
    assert time_ago(now - timedelta(seconds=20)) == 'just now'
    assert time_ago(now - timedelta(minutes=5)) == '5m ago'
    assert time_ago(now - timedelta(hours=3)) == '3h ago'
    assert time_ago(now - timedelta(days=2)) == '2d ago'
    assert time_ago(now - timedelta(days=65)) == '2mo ago'


def test_safe_float_and_truncate_text():
    from app.utils.helpers import safe_float, truncate_text
    assert safe_float('1999.5') == 1999.5
    assert safe_float('bad', 5.0) == 5.0
    assert safe_float(None) == 0.0
    assert truncate_text(None) == ''
    assert truncate_text('Eventora Summit Hall', 11) == 'Eventora...'
