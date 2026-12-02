from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Venue, VenueBooking, Event, Notification
from app.utils.decorators import organizer_required
from datetime import datetime

venues_bp = Blueprint('venues', __name__)


@venues_bp.route('/')
def index():
    q = request.args.get('q', '')
    cap = request.args.get('capacity', '')
    city = request.args.get('city', '')
    query = Venue.query.filter_by(is_active=True)
    if q:
        query = query.filter(Venue.name.ilike(f'%{q}%') | Venue.description.ilike(f'%{q}%'))
    if cap:
        query = query.filter(Venue.capacity >= int(cap))
    if city:
        query = query.filter(Venue.city.ilike(f'%{city}%'))
    venues = query.all()
    return render_template('venues/list.html', venues=venues, q=q, cap=cap, city=city)


@venues_bp.route('/<int:vid>')
def detail(vid):
    venue = Venue.query.get_or_404(vid)
    upcoming_bookings = VenueBooking.query.filter_by(
        venue_id=vid, status='confirmed'
    ).filter(VenueBooking.start_date >= datetime.utcnow()).all()
    return render_template('venues/detail.html', venue=venue,
                           upcoming_bookings=upcoming_bookings)
