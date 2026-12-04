from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user


def role_required(*roles):
    """Restrict route access to authenticated users with one of the specified roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    """Require administrator role for protected admin routes."""
    return role_required('admin')(f)


def organizer_required(f):
    """Allow organizer or admin users to access event management routes."""
    return role_required('organizer', 'admin')(f)


def vendor_required(f):
    return role_required('vendor', 'admin')(f)
