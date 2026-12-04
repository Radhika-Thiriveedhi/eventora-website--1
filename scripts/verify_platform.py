"""
Eventora Platform Verification & Health Check Script
Validates application initialization, registered blueprints, public endpoints,
JSON APIs, and security headers using isolated in-memory testing configuration.
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db


def verify_platform():
    print("=" * 64)
    print("          EVENTORA EVENT MANAGEMENT PLATFORM HEALTH CHECK       ")
    print("=" * 64)

    app = create_app('testing')
    client = app.test_client()

    with app.app_context():
        db.create_all()
        try:
            blueprints = sorted(app.blueprints.keys())
            print(f"[1/3] Registered {len(blueprints)} blueprints: {', '.join(blueprints)}")

            public_routes = [
                '/',
                '/about',
                '/contact',
                '/health',
                '/events',
                '/api/events',
                '/venues/',
                '/venues/api/list',
                '/vendors/',
                '/vendors/api/list',
            ]
            print("[2/3] Probing public endpoints & JSON APIs...")
            for route in public_routes:
                res = client.get(route)
                assert res.status_code == 200, f"Expected HTTP 200 for {route}, got {res.status_code}"
                assert res.headers.get('X-Content-Type-Options') == 'nosniff'
                print(f"  - {route:<25} [HTTP {res.status_code}] OK")

            health = client.get('/health').get_json()
            assert health.get('status') == 'ok'
            print(f"[3/3] Health diagnostics verified: {health}")
            print("=" * 64)
            print("        ALL EVENTORA SYSTEM CHECKS PASSED CLEANLY              ")
            print("=" * 64)
        finally:
            db.session.remove()
            db.drop_all()


if __name__ == '__main__':
    verify_platform()
