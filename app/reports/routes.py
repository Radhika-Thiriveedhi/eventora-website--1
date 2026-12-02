from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Event, Booking, Expense, Budget, Guest, VendorBooking
from app.utils.decorators import organizer_required, admin_required
from sqlalchemy import func, extract

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/')
@login_required
@organizer_required
def index():
    if current_user.role == 'admin':
        events = Event.query.all()
        total_revenue = db.session.query(func.sum(Booking.total_amount)).filter_by(
            payment_status='paid').scalar() or 0
        total_bookings = Booking.query.count()
        total_events = Event.query.count()
    else:
        events = Event.query.filter_by(organizer_id=current_user.id).all()
        event_ids = [e.id for e in events]
        total_revenue = db.session.query(func.sum(Booking.total_amount)).filter(
            Booking.event_id.in_(event_ids), Booking.payment_status == 'paid').scalar() or 0
        total_bookings = Booking.query.filter(Booking.event_id.in_(event_ids)).count() if event_ids else 0
        total_events = len(events)

    category_rows = db.session.query(
        Event.category, func.count(Event.id)
    ).group_by(Event.category).all()
    category_data = [[r[0] or 'other', int(r[1])] for r in category_rows]

    monthly_rows = db.session.query(
        extract('month', Booking.created_at).label('month'),
        func.count(Booking.id).label('count')
    ).group_by('month').order_by('month').all()
    monthly_data = [[int(r[0] or 1), int(r[1])] for r in monthly_rows]

    return render_template('reports/index.html', events=events,
                           total_revenue=total_revenue, total_bookings=total_bookings,
                           total_events=total_events, category_data=category_data,
                           monthly_data=monthly_data)
