#!/usr/bin/env python3
"""
Script to create the first admin user.
Run this once before using the system.

Usage:
    python create_admin.py
"""

from datetime import datetime, timezone, date
from app.database import SessionLocal, engine, Base
from app.models import *
from app.models.user.user import User
from app.models.user.admin import Admin
from app.security import get_password_hash
from app.enums import Role


def create_admin(
    name: str = "Admin",
    email: str = "admin@school.com",
    password: str = "admin123",
    date_of_birth: date = date(1980, 1, 1),
):
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"User with email '{email}' already exists!")
            return False

        admin_user = User(
            name=name,
            email=email,
            password_hash=get_password_hash(password),
            role=Role.ADMIN,
            date_of_birth=date_of_birth,
            created_at=datetime.now(timezone.utc),
        )

        db.add(admin_user)
        db.flush()

        admin_record = Admin(user_id=admin_user.id)
        db.add(admin_record)

        db.commit()

        print("Admin user created successfully!")
        return True

    except Exception as e:
        db.rollback()
        print(f"Error creating admin: {e}")
        return False

    finally:
        db.close()
