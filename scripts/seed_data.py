"""
Seed initial realistic demo data for Eventora.
Includes Admin, Organizers, Vendors, Venues, Events, Budgets, Expenses, Guests, Bookings, Notifications.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from datetime import datetime, timedelta
import random
from app import create_app
from app.extensions import db
from app.models import (
    User, Event, Venue, VendorProfile, Booking, Budget, Expense,
    Guest, Notification, VenueBooking, VendorBooking, VendorReview
)
from app.utils.helpers import generate_booking_ref, generate_invitation_code, slugify

app = create_app('development')

with app.app_context():
    print("Dropping and recreating all Eventora tables...")
    os.makedirs(os.path.join(app.root_path, '..', 'instance'), exist_ok=True)
    db.drop_all()
    db.create_all()

    # 1. USERS
    print("Seeding Users...")
    admin = User(
        name="Aarav Singhania",
        email="admin@eventora.com",
        role="admin",
        phone="+91 98200 11223",
        bio="Lead platform supervisor and compliance administrator.",
        is_active=True,
        is_verified=True
    )
    admin.set_password("admin123")

    organizer1 = User(
        name="Rohan Varma",
        email="organizer@eventora.com",
        role="organizer",
        phone="+91 98111 22334",
        bio="Senior Event Director at Celestial Events. Specializing in luxury weddings and tech symposiums.",
        is_active=True,
        is_verified=True
    )
    organizer1.set_password("test123")

    organizer2 = User(
        name="Ananya Kapoor",
        email="ananya@eventora.com",
        role="organizer",
        phone="+91 98333 44556",
        bio="Festival and concert producer across western India.",
        is_active=True,
        is_verified=True
    )
    organizer2.set_password("test123")

    vendor_user1 = User(
        name="Vikramaditya Catering Co.",
        email="vendor@eventora.com",
        role="vendor",
        phone="+91 98444 55667",
        bio="Gourmet multi-cuisine catering for weddings, royal galas, and corporate dinners.",
        is_active=True,
        is_verified=True
    )
    vendor_user1.set_password("test123")

    vendor_user2 = User(
        name="Lumiere Cinematic Studios",
        email="photo@eventora.com",
        role="vendor",
        phone="+91 98555 66778",
        bio="National award-winning wedding and live concert photography crew.",
        is_active=True,
        is_verified=True
    )
    vendor_user2.set_password("test123")

    vendor_user3 = User(
        name="Aura Sound & Stage Lighting",
        email="sound@eventora.com",
        role="vendor",
        phone="+91 98666 77889",
        bio="Concert-grade line-array sound systems and intelligent dynamic lighting rigs.",
        is_active=True,
        is_verified=True
    )
    vendor_user3.set_password("test123")

    customer1 = User(
        name="Priya Deshmukh",
        email="customer@eventora.com",
        role="customer",
        phone="+91 98777 88990",
        bio="Avid attendee of design festivals and classical music nights.",
        is_active=True,
        is_verified=True
    )
    customer1.set_password("test123")

    customer2 = User(
        name="Karan Malhotra",
        email="karan@eventora.com",
        role="customer",
        phone="+91 98888 99001",
        bio="Tech entrepreneur looking for corporate conferences and networking fests.",
        is_active=True,
        is_verified=True
    )
    customer2.set_password("test123")

    db.session.add_all([admin, organizer1, organizer2, vendor_user1, vendor_user2, vendor_user3, customer1, customer2])
    db.session.commit()

    # 2. VENDOR PROFILES
    print("Seeding Vendor Profiles...")
    vp1 = VendorProfile(
        user_id=vendor_user1.id,
        business_name="Vikramaditya Catering Co.",
        category="catering",
        description="Providing luxury culinary experiences from royal Awadhi & Rajasthani spreads to contemporary European live counters.",
        base_price=45000,
        price_unit="per event",
        is_verified=True,
        is_available=True,
        rating=4.9,
        total_reviews=18,
        location="Bandra, Mumbai",
        website="https://vikramadityacatering.com"
    )

    vp2 = VendorProfile(
        user_id=vendor_user2.id,
        business_name="Lumiere Cinematic Studios",
        category="photography",
        description="Documenting moments that matter with 4K cinematography, drone aerial coverage, and fine-art candid photography.",
        base_price=35000,
        price_unit="per day",
        is_verified=True,
        is_available=True,
        rating=4.8,
        total_reviews=24,
        location="Colaba, Mumbai",
        website="https://lumierestudios.in"
    )

    vp3 = VendorProfile(
        user_id=vendor_user3.id,
        business_name="Aura Sound & Stage Lighting",
        category="lighting",
        description="Comprehensive audiovisual production, trussing, beam projection, and acoustics calibration for corporate fests and concerts.",
        base_price=50000,
        price_unit="per event",
        is_verified=True,
        is_available=True,
        rating=4.7,
        total_reviews=12,
        location="Andheri, Mumbai",
        website="https://aurasound.in"
    )

    db.session.add_all([vp1, vp2, vp3])
    db.session.commit()

    db.session.commit()
