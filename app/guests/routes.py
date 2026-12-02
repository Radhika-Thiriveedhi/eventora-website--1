from flask import Blueprint, render_template, redirect, url_for, flash, request, make_response
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Guest, Event
from app.utils.decorators import organizer_required
from app.utils.helpers import generate_invitation_code
import csv, io

guests_bp = Blueprint('guests', __name__)


@guests_bp.route('/event/<int:eid>')
@login_required
@organizer_required
def list_guests(eid):
    event = Event.query.get_or_404(eid)
    if current_user.role != 'admin' and event.organizer_id != current_user.id:
        flash('Not authorised.', 'danger')
        return redirect(url_for('events.index'))
    q = request.args.get('q', '')
    rsvp = request.args.get('rsvp', '')
    query = Guest.query.filter_by(event_id=eid)
    if q:
        query = query.filter(Guest.name.ilike(f'%{q}%') | Guest.email.ilike(f'%{q}%'))
    if rsvp:
        query = query.filter_by(rsvp_status=rsvp)
    guests = query.all()
    confirmed = Guest.query.filter_by(event_id=eid, rsvp_status='confirmed').count()
    declined = Guest.query.filter_by(event_id=eid, rsvp_status='declined').count()
    pending = Guest.query.filter_by(event_id=eid, rsvp_status='pending').count()
    return render_template('guests/list.html', event=event, guests=guests,
                           confirmed=confirmed, declined=declined, pending=pending,
                           q=q, rsvp=rsvp)


@guests_bp.route('/event/<int:eid>/add', methods=['POST'])
@login_required
@organizer_required
def add_guest(eid):
    event = Event.query.get_or_404(eid)
    name = request.form.get('name', '').strip()
    if not name:
        flash('Guest name is required.', 'danger')
        return redirect(url_for('guests.list_guests', eid=eid))
    guest = Guest(
        event_id=eid,
        name=name,
        email=request.form.get('email'),
        phone=request.form.get('phone'),
        invitation_code=generate_invitation_code(),
        notes=request.form.get('notes')
    )
    db.session.add(guest)
    db.session.commit()
    flash(f'Guest "{name}" added.', 'success')
    return redirect(url_for('guests.list_guests', eid=eid))
