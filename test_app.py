#!/usr/bin/env python
"""Test that all major pages render without errors"""
from app import app

with app.app_context():
    from models import db, User, Workshop
    
    # Check if database tables exist
    print("\n=== DATABASE SCHEMA ===")
    print("Workshop columns:", list(Workshop.__table__.columns.keys()))
    
    # Get count of records
    user_count = db.session.query(User).count()
    workshop_count = db.session.query(Workshop).count()
    print(f"Users in DB: {user_count}")
    print(f"Workshops in DB: {workshop_count}")
    
    # Check first workshop if exists
    if workshop_count > 0:
        first_ws = db.session.query(Workshop).first()
        print(f"\nFirst workshop: {first_ws.title}")
        print(f"  - video_url: {first_ws.video_url}")
        print(f"  - learning_objectives: {first_ws.learning_objectives}")
        print(f"  - live_class_time: {first_ws.live_class_time}")
        print(f"  - live_class_bonus_xp: {first_ws.live_class_bonus_xp}")
    
    # Test template rendering
    print("\n=== TEMPLATE RENDERING TEST ===")
    with app.test_client() as client:
        # Test homepage
        try:
            r = client.get('/')
            print(f"Homepage: {r.status_code} OK" if r.status_code == 200 else f"Homepage: {r.status_code} ERROR")
        except Exception as e:
            print(f"Homepage: ERROR - {str(e)[:100]}")
        
        # Test workshops
        try:
            r = client.get('/workshops')
            print(f"Workshops: {r.status_code} OK" if r.status_code == 200 else f"Workshops: {r.status_code} ERROR")
        except Exception as e:
            print(f"Workshops: ERROR - {str(e)[:100]}")
        
        # Test dashboard (will redirect to login)
        try:
            r = client.get('/dashboard', follow_redirects=False)
            print(f"Dashboard: {r.status_code} OK (redirect)" if r.status_code == 302 else f"Dashboard: {r.status_code}")
        except Exception as e:
            print(f"Dashboard: ERROR - {str(e)[:100]}")
        
        # Test register page
        try:
            r = client.get('/register')
            print(f"Register: {r.status_code} OK" if r.status_code == 200 else f"Register: {r.status_code} ERROR")
        except Exception as e:
            print(f"Register: ERROR - {str(e)[:100]}")
        
        # Test login page
        try:
            r = client.get('/login')
            print(f"Login: {r.status_code} OK" if r.status_code == 200 else f"Login: {r.status_code} ERROR")
        except Exception as e:
            print(f"Login: ERROR - {str(e)[:100]}")

print("\n✅ All tests completed")

