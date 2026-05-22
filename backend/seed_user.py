from app import app
from models.db import db
from models.user import User

with app.app_context():
    existing = User.query.filter_by(email="admin@test.com").first()
    if not existing:
        user = User(
            full_name="System Admin",
            email="admin@test.com",
            password_hash="123456",  # plain for now, will hash later
            role="admin",
            status="active"
        )
        db.session.add(user)
        db.session.commit()
        print("Sample user created.")
    else:
        print("User already exists.")