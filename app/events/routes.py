from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Event, Venue, VendorProfile, Booking, Budget, Expense, Guest, Notification, VendorBooking
from app.utils.decorators import organizer_required
from app.utils.helpers import generate_booking_ref, slugify
from datetime import datetime

events_bp = Blueprint('events', __name__)


@events_bp.route('/')
@login_required
def index():
    if current_user.role == 'organizer':
        evts = Event.query.filter_by(organizer_id=current_user.id).order_by(Event.event_date.desc()).all()
    elif current_user.role == 'admin':
        evts = Event.query.order_by(Event.event_date.desc()).all()
    else:
        evts = Event.query.filter_by(is_public=True).order_by(Event.event_date.desc()).all()
    return render_template('organizer/events.html', events=evts)
