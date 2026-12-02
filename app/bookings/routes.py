from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Booking, Event, Notification
from app.utils.helpers import generate_booking_ref
from datetime import datetime

bookings_bp = Blueprint('bookings', __name__)


@bookings_bp.route('/')
@login_required
def index():
    if current_user.role == 'customer':
        bks = Booking.query.filter_by(customer_id=current_user.id).order_by(
            Booking.created_at.desc()).all()
    elif current_user.role == 'organizer':
        event_ids = [e.id for e in Event.query.filter_by(organizer_id=current_user.id).all()]
        bks = Booking.query.filter(Booking.event_id.in_(event_ids)).order_by(
            Booking.created_at.desc()).all()
    else:
        bks = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template('bookings/list.html', bookings=bks)
