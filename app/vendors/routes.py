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


@vendors_bp.route('/my-profile', methods=['GET', 'POST'])
@login_required
@vendor_required
def my_profile():
    profile = VendorProfile.query.filter_by(user_id=current_user.id).first()
    if request.method == 'POST':
        if not profile:
            profile = VendorProfile(user_id=current_user.id,
                                     business_name=request.form.get('business_name', ''))
            db.session.add(profile)
        profile.business_name = request.form.get('business_name', '').strip()
        profile.category = request.form.get('category', 'other')
        profile.description = request.form.get('description')
        profile.base_price = float(request.form.get('base_price') or 0)
        profile.price_unit = request.form.get('price_unit', 'per event')
        profile.location = request.form.get('location')
        profile.website = request.form.get('website')
        profile.is_available = bool(request.form.get('is_available'))
        db.session.commit()
        flash('Vendor profile updated!', 'success')
        return redirect(url_for('vendors.my_profile'))
    categories = ['catering', 'photography', 'decoration', 'lighting',
                  'music', 'transport', 'equipment', 'other']
    return render_template('vendor/profile.html', profile=profile, categories=categories)
