from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import (User, Event, Venue, VendorProfile, Booking, VendorBooking,
                         VenueBooking, Notification)
from app.utils.decorators import admin_required
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_events = Event.query.count()
    total_bookings = Booking.query.count()
    total_vendors = VendorProfile.query.count()
    pending_vendors = VendorProfile.query.filter_by(is_verified=False).count()
    recent_bookings = Booking.query.order_by(Booking.created_at.desc()).limit(8).all()
    recent_users = User.query.order_by(User.created_at.desc()).limit(6).all()
    upcoming_events = Event.query.filter(
        Event.event_date >= datetime.utcnow(),
        Event.status.in_(['planned', 'ongoing'])
    ).order_by(Event.event_date).limit(5).all()
    revenue = db.session.query(db.func.sum(Booking.total_amount)).filter(
        Booking.payment_status == 'paid').scalar() or 0
    return render_template('admin/dashboard.html',
        total_users=total_users, total_events=total_events,
        total_bookings=total_bookings, total_vendors=total_vendors,
        pending_vendors=pending_vendors, recent_bookings=recent_bookings,
        recent_users=recent_users, upcoming_events=upcoming_events,
        revenue=revenue)
