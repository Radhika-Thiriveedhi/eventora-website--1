from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.models import VendorProfile, VendorBooking, VendorReview, Event, Notification, User
from app.utils.decorators import vendor_required, organizer_required
from datetime import datetime

vendors_bp = Blueprint('vendors', __name__)


@vendors_bp.route('/')
def index():
    q = request.args.get('q', '')
    category = request.args.get('category', '')
    query = VendorProfile.query.filter_by(is_verified=True, is_available=True)
    if q:
        query = query.filter(
            VendorProfile.business_name.ilike(f'%{q}%') |
            VendorProfile.description.ilike(f'%{q}%')
        )
    if category:
        query = query.filter_by(category=category)
    vendors = query.all()
    categories = ['catering', 'photography', 'decoration', 'lighting',
                  'music', 'transport', 'equipment', 'other']
    return render_template('vendors/list.html', vendors=vendors, q=q,
                           category=category, categories=categories)


@vendors_bp.route('/<int:vid>')
def detail(vid):
    vendor = VendorProfile.query.get_or_404(vid)
    reviews = vendor.reviews.order_by(VendorReview.created_at.desc()).all()
    return render_template('vendors/detail.html', vendor=vendor, reviews=reviews)
