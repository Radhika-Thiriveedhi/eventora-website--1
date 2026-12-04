from datetime import datetime, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Venue, VendorProfile, Event, Booking, Budget, Expense, Guest, Notification


def test_end_to_end_event_ecosystem_lifecycle():
    """Verify complete multi-role Eventora flow from vendor approval through revenue reporting."""
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        try:
            admin = User(name='E2E Admin', email='e2eadm@test.com', role='admin', is_active=True, is_verified=True)
            admin.set_password('pass123')
            org = User(name='E2E Org', email='e2eorg@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            vuser = User(name='E2E Vendor', email='e2evend@test.com', role='vendor', is_active=True)
            vuser.set_password('pass123')
            cust = User(name='E2E Cust', email='e2ecust@test.com', role='customer', is_active=True)
            cust.set_password('pass123')
            db.session.add_all([admin, org, vuser, cust])
            db.session.commit()

            vp = VendorProfile(user_id=vuser.id, business_name='Gala Lights', category='lighting', base_price=15000.0)
            venue = Venue(name='Skyline Pavilion', city='Bengaluru', capacity=500, price_per_day=45000.0, managed_by=org.id)
            db.session.add_all([vp, venue])
            db.session.commit()

            client = app.test_client()

            # 1. Admin verifies vendor
            client.post('/auth/login', data={'email': 'e2eadm@test.com', 'password': 'pass123'})
            assert client.get(f'/admin/vendors/{vp.id}/verify', follow_redirects=True).status_code == 200
            client.get('/auth/logout')

            # 2. Organizer creates event, budget, expense, and guest
            client.post('/auth/login', data={'email': 'e2eorg@test.com', 'password': 'pass123'})
            start_dt = (datetime.utcnow() + timedelta(days=12)).strftime('%Y-%m-%dT%H:%M')
            assert client.post('/organizer/events/create', data={
                'title': 'E2E Innovation Summit',
                'category': 'corporate',
                'status': 'planned',
                'event_date': start_dt,
                'location': 'Bengaluru',
                'ticket_price': '1200',
                'is_public': 'on',
                'venue_id': str(venue.id),
            }, follow_redirects=True).status_code == 200

            ev = Event.query.filter_by(title='E2E Innovation Summit').first()
            assert ev is not None
            client.post(f'/budget/event/{ev.id}/set', data={'total_budget': '100000'}, follow_redirects=True)
            client.post(f'/budget/event/{ev.id}/add-expense', data={
                'category': 'lighting', 'description': 'Main Stage', 'estimated_amount': '15000', 'actual_amount': '14000'
            }, follow_redirects=True)
            client.post(f'/guests/event/{ev.id}/add', data={'name': 'VIP Attendee', 'email': 'vip@test.com'}, follow_redirects=True)
            client.get('/auth/logout')

            # 3. Customer books 2 tickets
            client.post('/auth/login', data={'email': 'e2ecust@test.com', 'password': 'pass123'})
            assert client.post(f'/bookings/book/{ev.id}', data={'tickets': '2'}, follow_redirects=True).status_code == 200
            bk = Booking.query.filter_by(event_id=ev.id, customer_id=cust.id).first()
            assert bk is not None and bk.total_amount == 2400.0
            client.get('/auth/logout')

            # 4. Organizer confirms booking & verifies reports API
            client.post('/auth/login', data={'email': 'e2eorg@test.com', 'password': 'pass123'})
            assert client.post(f'/bookings/{bk.id}/confirm', follow_redirects=True).status_code == 200
            rep = client.get('/reports/api/summary').get_json()
            assert rep['total_events'] == 1
            assert rep['total_bookings'] == 1
            assert rep['total_revenue'] == 2400.0
        finally:
            db.session.remove()
            db.drop_all()


def test_end_to_end_venue_overlap_blocks_double_booking():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        try:
            org = User(name='VenOrg', email='venorg@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            db.session.add(org)
            db.session.commit()

            venue = Venue(name='Heritage Courtyard', city='Jaipur', capacity=300, price_per_day=30000.0)
            db.session.add(venue)
            db.session.commit()

            from app.models import VenueBooking
            confirmed = VenueBooking(
                venue_id=venue.id,
                organizer_id=org.id,
                start_date=datetime.utcnow() + timedelta(days=5),
                end_date=datetime.utcnow() + timedelta(days=7),
                status='confirmed',
                total_amount=60000.0,
            )
            db.session.add(confirmed)
            db.session.commit()

            client = app.test_client()
            client.post('/auth/login', data={'email': 'venorg@test.com', 'password': 'pass123'})
            overlap_start = (datetime.utcnow() + timedelta(days=6)).strftime('%Y-%m-%d')
            overlap_end = (datetime.utcnow() + timedelta(days=8)).strftime('%Y-%m-%d')
            res = client.post(f'/venues/{venue.id}/book', data={
                'start_date': overlap_start,
                'end_date': overlap_end,
            }, follow_redirects=True)
            assert b'already booked for those dates' in res.data
        finally:
            db.session.remove()
            db.drop_all()
